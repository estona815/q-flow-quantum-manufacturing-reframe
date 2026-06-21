from __future__ import annotations

import math
import random
from typing import Any

from evaluator import evaluate_solution


def _precedence_maps(instance: dict[str, Any]) -> tuple[dict[str, list[str]], dict[str, int]]:
    successors: dict[str, list[str]] = {job["job_id"]: [] for job in instance["jobs"]}
    indegree: dict[str, int] = {job["job_id"]: 0 for job in instance["jobs"]}
    for predecessor, successor in instance["precedence"]:
        successors[predecessor].append(successor)
        indegree[successor] += 1
    return successors, indegree


def _priority_base(instance: dict[str, Any]) -> dict[str, float]:
    scores: dict[str, float] = {}
    for job in instance["jobs"]:
        scores[job["job_id"]] = (
            job["due_slot"] * 0.4
            - (0.35 if job["inspection_required"] else 0.0)
            + job["release_slot"] * 0.15
            - job["priority_weight"] * 0.2
        )
    return scores


def _topological_priority_order(
    instance: dict[str, Any],
    priority_scores: dict[str, float],
    rng: random.Random | None = None,
    noise_scale: float = 0.0,
) -> list[str]:
    successors, indegree = _precedence_maps(instance)
    available = sorted([job_id for job_id, degree in indegree.items() if degree == 0])
    order: list[str] = []

    while available:
        available.sort(
            key=lambda job_id: (
                priority_scores.get(job_id, 0.0) + ((rng.random() - 0.5) * noise_scale if rng else 0.0),
                job_id,
            )
        )
        job_id = available.pop(0)
        order.append(job_id)
        for successor in successors[job_id]:
            indegree[successor] -= 1
            if indegree[successor] == 0:
                available.append(successor)
    return order


def _previous_task(machine_schedule: list[dict[str, Any]], start: int) -> dict[str, Any] | None:
    previous = None
    for task in machine_schedule:
        if task["finish"] <= start:
            previous = task
        else:
            break
    return previous


def _earliest_start(machine_schedule: list[dict[str, Any]], earliest: int, duration: int, horizon: int) -> int | None:
    candidate = earliest
    for task in machine_schedule:
        if candidate + duration <= task["start"]:
            return candidate
        candidate = max(candidate, task["finish"])
    if candidate + duration <= horizon:
        return candidate
    return None


def constructive_schedule(
    instance: dict[str, Any],
    *,
    priority_scores: dict[str, float] | None = None,
    machine_bias: dict[tuple[str, str], float] | None = None,
    rng: random.Random | None = None,
    noise_scale: float = 0.0,
) -> dict[str, Any]:
    jobs = {job["job_id"]: job for job in instance["jobs"]}
    processing_times: dict[str, dict[str, int]] = instance["processing_times"]
    horizon = instance["metadata"]["time_slots"]
    priority_scores = priority_scores or _priority_base(instance)
    machine_bias = machine_bias or {}
    order = _topological_priority_order(instance, priority_scores, rng=rng, noise_scale=noise_scale)
    machine_schedules: dict[str, list[dict[str, Any]]] = {machine["machine_id"]: [] for machine in instance["machines"]}
    assignments: dict[str, dict[str, Any]] = {}
    finish_times: dict[str, int] = {}

    for job_id in order:
        job = jobs[job_id]
        predecessors = [pred for pred, succ in instance["precedence"] if succ == job_id]
        earliest_from_precedence = max([finish_times.get(pred, job["release_slot"]) for pred in predecessors] or [job["release_slot"]])
        earliest_allowed = max(job["release_slot"], earliest_from_precedence)

        candidates: list[tuple[float, str, int, int]] = []
        for machine_id, duration in processing_times[job_id].items():
            machine_schedule = machine_schedules[machine_id]
            machine_schedule.sort(key=lambda row: (row["start"], row["job_id"]))
            start = _earliest_start(machine_schedule, earliest_allowed, duration, horizon)
            if start is None:
                start = max(0, horizon - duration)
            previous_task = _previous_task(machine_schedule, start)
            finish = start + duration
            wait = max(0, start - earliest_allowed)
            inspection_late = max(0, finish - job["due_slot"]) if job["inspection_required"] else 0
            setup_cost = 1.0 if previous_task and previous_task["product_family"] != job["product_family"] else 0.0
            local_score = (
                finish
                + wait * 0.8
                + inspection_late * 1.5
                + setup_cost * 0.75
                + machine_bias.get((job_id, machine_id), 0.0)
                + ((rng.random() - 0.5) * noise_scale if rng else 0.0)
            )
            candidates.append((local_score, machine_id, start, duration))

        _, machine_id, start, duration = min(candidates, key=lambda item: (item[0], item[2], item[1]))
        task = {
            "job_id": job_id,
            "machine_id": machine_id,
            "start": start,
            "finish": start + duration,
            "product_family": job["product_family"],
        }
        machine_schedules[machine_id].append(task)
        machine_schedules[machine_id].sort(key=lambda row: (row["start"], row["job_id"]))
        assignments[job_id] = {"machine_id": machine_id, "start": start}
        finish_times[job_id] = start + duration

    return {"assignments": assignments, "meta": {"order": order}}


def run_greedy(instance: dict[str, Any]) -> dict[str, Any]:
    return constructive_schedule(instance)


def run_random_search(
    instance: dict[str, Any],
    *,
    iterations: int = 250,
    seed: int = 11,
) -> dict[str, Any]:
    rng = random.Random(seed)
    base_priority = _priority_base(instance)
    best_solution = constructive_schedule(instance, priority_scores=base_priority)
    best_score = evaluate_solution(instance, best_solution)["objective_score"]

    machines = [machine["machine_id"] for machine in instance["machines"]]
    jobs = [job["job_id"] for job in instance["jobs"]]
    for _ in range(iterations):
        priority_scores = {
            job_id: base_priority[job_id] + rng.uniform(-1.0, 1.0)
            for job_id in jobs
        }
        machine_bias = {
            (job_id, machine_id): rng.uniform(-0.75, 0.75)
            for job_id in jobs
            for machine_id in machines
        }
        candidate = constructive_schedule(
            instance,
            priority_scores=priority_scores,
            machine_bias=machine_bias,
            rng=rng,
            noise_scale=0.35,
        )
        candidate_score = evaluate_solution(instance, candidate)["objective_score"]
        if candidate_score < best_score:
            best_solution = candidate
            best_score = candidate_score

    return best_solution


def run_simulated_annealing(
    instance: dict[str, Any],
    *,
    iterations: int = 900,
    seed: int = 23,
) -> dict[str, Any]:
    rng = random.Random(seed)
    jobs = [job["job_id"] for job in instance["jobs"]]
    machines = [machine["machine_id"] for machine in instance["machines"]]
    current_priority = _priority_base(instance)
    current_bias = {(job_id, machine_id): 0.0 for job_id in jobs for machine_id in machines}

    current_solution = constructive_schedule(instance, priority_scores=current_priority, machine_bias=current_bias)
    current_eval = evaluate_solution(instance, current_solution)
    current_score = current_eval["objective_score"]
    best_solution = current_solution
    best_score = current_score
    best_meta = {"iterations": iterations, "accepted_moves": 0}
    accepted_moves = 0

    for step in range(iterations):
        temperature = 3.5 * ((0.02 / 3.5) ** (step / max(1, iterations - 1)))
        next_priority = dict(current_priority)
        next_bias = dict(current_bias)

        if rng.random() < 0.6:
            job_id = rng.choice(jobs)
            next_priority[job_id] += rng.uniform(-0.9, 0.9)
        else:
            job_id = rng.choice(jobs)
            machine_id = rng.choice(machines)
            next_bias[(job_id, machine_id)] += rng.uniform(-0.6, 0.6)

        candidate_solution = constructive_schedule(
            instance,
            priority_scores=next_priority,
            machine_bias=next_bias,
            rng=rng,
            noise_scale=0.15,
        )
        candidate_score = evaluate_solution(instance, candidate_solution)["objective_score"]
        delta = candidate_score - current_score
        if delta <= 0 or rng.random() < math.exp(-delta / max(temperature, 1e-9)):
            current_priority = next_priority
            current_bias = next_bias
            current_solution = candidate_solution
            current_score = candidate_score
            accepted_moves += 1
            if current_score < best_score:
                best_solution = current_solution
                best_score = current_score

    best_meta["accepted_moves"] = accepted_moves
    best_solution.setdefault("meta", {}).update(best_meta)
    return best_solution
