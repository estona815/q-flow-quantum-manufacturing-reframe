from __future__ import annotations

from typing import Any


DEFAULT_WEIGHTS = {
    "makespan": 6.0,
    "waiting": 2.5,
    "idle": 1.5,
    "inspection": 3.5,
    "setup": 1.0,
    "violation": 50.0,
    "release": 10.0,
}


def _job_maps(instance: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, int]]]:
    jobs = {job["job_id"]: job for job in instance["jobs"]}
    return jobs, instance["processing_times"]


def evaluate_solution(
    instance: dict[str, Any],
    solution: dict[str, Any],
    *,
    weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    weights = {**DEFAULT_WEIGHTS, **(weights or {})}
    jobs, processing_times = _job_maps(instance)
    horizon = instance["metadata"]["time_slots"]
    assignments = solution.get("assignments", {})

    machine_rows: dict[str, list[dict[str, Any]]] = {machine["machine_id"]: [] for machine in instance["machines"]}
    finish_times: dict[str, int] = {}
    schedule_rows: list[dict[str, Any]] = []

    missing_jobs = 0
    ineligible_machine = 0
    horizon_violations = 0
    release_violations = 0

    for job_id, job in jobs.items():
        assignment = assignments.get(job_id)
        if assignment is None:
            missing_jobs += 1
            continue

        machine_id = assignment["machine_id"]
        duration = processing_times[job_id].get(machine_id)
        if duration is None:
            ineligible_machine += 1
            machine_id = min(processing_times[job_id], key=processing_times[job_id].get)
            duration = processing_times[job_id][machine_id]

        start = int(assignment["start"])
        finish = start + duration
        if start < job["release_slot"]:
            release_violations += 1
        if start < 0 or finish > horizon:
            horizon_violations += 1

        row = {
            "job_id": job_id,
            "machine_id": machine_id,
            "start": start,
            "finish": finish,
            "duration": duration,
            "product_family": job["product_family"],
            "inspection_required": job["inspection_required"],
            "due_slot": job["due_slot"],
            "release_slot": job["release_slot"],
        }
        schedule_rows.append(row)
        machine_rows[machine_id].append(row)
        finish_times[job_id] = finish

    overlap_violations = 0
    setup_cost = 0.0
    machine_idle_time = 0
    for machine_id, rows in machine_rows.items():
        rows.sort(key=lambda item: (item["start"], item["job_id"]))
        for index in range(len(rows) - 1):
            current = rows[index]
            nxt = rows[index + 1]
            if nxt["start"] < current["finish"]:
                overlap_violations += 1
            else:
                machine_idle_time += nxt["start"] - current["finish"]
            if nxt["product_family"] != current["product_family"]:
                setup_cost += instance.get("setup_penalty", 1.0)

    precedence_violations = 0
    waiting_time = 0
    for predecessor, successor in instance["precedence"]:
        pred_finish = finish_times.get(predecessor)
        successor_assignment = assignments.get(successor)
        if pred_finish is None or successor_assignment is None:
            precedence_violations += 1
            continue
        successor_start = int(successor_assignment["start"])
        if successor_start < pred_finish:
            precedence_violations += 1
        else:
            waiting_time += successor_start - pred_finish

    for job_id, job in jobs.items():
        assignment = assignments.get(job_id)
        if assignment is None:
            continue
        predecessor_finish = max(
            [finish_times.get(predecessor, job["release_slot"]) for predecessor, successor in instance["precedence"] if successor == job_id]
            or [job["release_slot"]]
        )
        earliest_start = max(job["release_slot"], predecessor_finish)
        waiting_time += max(0, int(assignment["start"]) - earliest_start)

    inspection_lateness = 0
    for row in schedule_rows:
        if row["inspection_required"]:
            inspection_lateness += max(0, row["finish"] - row["due_slot"])

    makespan = max(finish_times.values(), default=0)
    constraint_violation_count = (
        missing_jobs
        + ineligible_machine
        + horizon_violations
        + overlap_violations
        + precedence_violations
        + release_violations
    )
    objective_score = (
        makespan * weights["makespan"]
        + waiting_time * weights["waiting"]
        + machine_idle_time * weights["idle"]
        + inspection_lateness * weights["inspection"]
        + setup_cost * weights["setup"]
        + constraint_violation_count * weights["violation"]
        + release_violations * weights["release"]
    )

    return {
        "objective_score": round(objective_score, 3),
        "constraint_violation_count": constraint_violation_count,
        "makespan": makespan,
        "waiting_time": waiting_time,
        "machine_idle_time": machine_idle_time,
        "inspection_lateness": inspection_lateness,
        "setup_cost": round(setup_cost, 3),
        "violation_breakdown": {
            "missing_jobs": missing_jobs,
            "ineligible_machine": ineligible_machine,
            "horizon_violations": horizon_violations,
            "overlap_violations": overlap_violations,
            "precedence_violations": precedence_violations,
            "release_violations": release_violations,
        },
        "schedule_rows": sorted(schedule_rows, key=lambda row: (row["machine_id"], row["start"], row["job_id"])),
    }
