from __future__ import annotations

import copy
import time
from typing import Any

from classical_baselines import run_greedy, run_random_search, run_simulated_annealing
from evaluator import evaluate_solution
from qubo_builder import build_qubo
from quantum_solver_sim import solve_qubo


def _job_lookup(instance: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {job["job_id"]: job for job in instance["jobs"]}


def qc_agent_review(
    instance: dict[str, Any],
    base_evaluation: dict[str, Any],
    disruption_slot: int,
) -> dict[str, Any]:
    jobs = _job_lookup(instance)
    future_rows = [row for row in base_evaluation["schedule_rows"] if row["finish"] > disruption_slot]
    machine_load: dict[str, int] = {}
    risk_rows: list[dict[str, Any]] = []

    for row in future_rows:
        machine_load[row["machine_id"]] = machine_load.get(row["machine_id"], 0) + row["duration"]
        job = jobs[row["job_id"]]
        risk_score = (
            job["rework_risk"] * 2.8
            + (0.6 if job["inspection_required"] else 0.0)
            + max(0, disruption_slot - job["release_slot"]) * 0.04
            + max(0, disruption_slot + 1 - job["due_slot"]) * 0.2
        )
        risk_rows.append(
            {
                "job_id": row["job_id"],
                "risk_score": round(risk_score, 3),
                "machine_id": row["machine_id"],
                "due_slot": job["due_slot"],
                "inspection_required": job["inspection_required"],
            }
        )

    risk_rows.sort(key=lambda item: (-item["risk_score"], item["due_slot"], item["job_id"]))
    critical_jobs = [row["job_id"] for row in risk_rows[: min(4, len(risk_rows))]]
    inspection_pressure = sum(1 for row in risk_rows if row["inspection_required"])
    bottleneck_machine = max(machine_load, key=machine_load.get) if machine_load else instance["machines"][0]["machine_id"]

    if inspection_pressure >= 3 or any(row["risk_score"] >= 1.25 for row in risk_rows[:2]):
        recovery_policy = "quality_first"
    elif len(future_rows) >= max(5, len(instance["jobs"]) // 2):
        recovery_policy = "balanced"
    else:
        recovery_policy = "throughput_first"

    return {
        "disruption_slot": disruption_slot,
        "bottleneck_machine": bottleneck_machine,
        "critical_jobs": critical_jobs,
        "inspection_pressure": inspection_pressure,
        "recovery_policy": recovery_policy,
        "unfinished_jobs": [row["job_id"] for row in future_rows],
        "risk_rows": risk_rows,
    }


def harness_agent_generate_scenarios(
    instance: dict[str, Any],
    qc_review: dict[str, Any],
) -> list[dict[str, Any]]:
    horizon = instance["metadata"]["time_slots"]
    disruption_slot = qc_review["disruption_slot"]
    repair_delay = 2 if horizon >= 7 else 1
    scenarios = [
        {
            "scenario_id": "machine_outage",
            "type": "machine_outage",
            "disruption_slot": disruption_slot,
            "machine_id": qc_review["bottleneck_machine"],
            "repair_delay": repair_delay,
            "policy": "throughput_first" if qc_review["recovery_policy"] == "throughput_first" else "balanced",
        },
        {
            "scenario_id": "inspection_spike",
            "type": "inspection_spike",
            "disruption_slot": max(1, disruption_slot - 1),
            "impacted_jobs": qc_review["critical_jobs"][: max(2, min(3, len(qc_review["critical_jobs"])))],
            "policy": "quality_first",
        },
    ]

    if len(instance["machines"]) >= 3 and qc_review["critical_jobs"]:
        scenarios.append(
            {
                "scenario_id": "combined_rework_wave",
                "type": "combined",
                "disruption_slot": disruption_slot,
                "machine_id": qc_review["bottleneck_machine"],
                "repair_delay": 1,
                "impacted_jobs": qc_review["critical_jobs"][: max(2, min(4, len(qc_review["critical_jobs"])))],
                "policy": "quality_first" if qc_review["inspection_pressure"] >= 2 else "balanced",
            }
        )
    return scenarios


def reframing_agent_apply(
    instance: dict[str, Any],
    base_evaluation: dict[str, Any],
    scenario: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    disruption_slot = int(scenario["disruption_slot"])
    updated = copy.deepcopy(instance)
    original_horizon = updated["metadata"]["time_slots"]
    horizon_extension = int(scenario.get("repair_delay", 0)) + max(1, len(scenario.get("impacted_jobs", [])) // 2)
    recovery_horizon = original_horizon + horizon_extension
    updated["metadata"]["time_slots"] = recovery_horizon
    processing_times = copy.deepcopy(instance["processing_times"])
    schedule_lookup = {row["job_id"]: row for row in base_evaluation["schedule_rows"]}
    impacted_jobs = set(scenario.get("impacted_jobs", []))

    completed_jobs = {
        row["job_id"] for row in base_evaluation["schedule_rows"] if row["finish"] <= disruption_slot
    }
    in_flight_jobs = {
        row["job_id"] for row in base_evaluation["schedule_rows"] if row["start"] < disruption_slot < row["finish"]
    }
    remaining_jobs: list[dict[str, Any]] = []

    for job in updated["jobs"]:
        job_id = job["job_id"]
        if job_id in completed_jobs:
            continue

        schedule_row = schedule_lookup.get(job_id)
        job["release_slot"] = max(job["release_slot"], disruption_slot)
        if job_id in in_flight_jobs:
            for machine_id in processing_times[job_id]:
                processing_times[job_id][machine_id] = min(
                    recovery_horizon,
                    processing_times[job_id][machine_id] + 1,
                )

        if job_id in impacted_jobs:
            job["inspection_required"] = True
            job["rework_risk"] = round(min(0.95, job["rework_risk"] + 0.22), 2)
            job["priority_weight"] = round(job["priority_weight"] + 0.18, 2)
            due_candidate = min(job["due_slot"], disruption_slot + max(1, recovery_horizon // 3))
            job["due_slot"] = max(job["release_slot"] + 1, due_candidate)
            for machine_id in processing_times[job_id]:
                processing_times[job_id][machine_id] = min(
                    recovery_horizon,
                    processing_times[job_id][machine_id] + 1,
                )

        if scenario["type"] in {"machine_outage", "combined"}:
            failed_machine = scenario["machine_id"]
            repair_delay = int(scenario.get("repair_delay", 1))
            if failed_machine in processing_times[job_id]:
                if len(processing_times[job_id]) > 1:
                    del processing_times[job_id][failed_machine]
                else:
                    job["release_slot"] = min(recovery_horizon - 1, job["release_slot"] + repair_delay)
                    processing_times[job_id][failed_machine] = min(
                        recovery_horizon,
                        processing_times[job_id][failed_machine] + repair_delay,
                    )

        if scenario["type"] in {"inspection_spike", "combined"} and schedule_row is not None:
            if schedule_row["machine_id"] == scenario.get("machine_id"):
                job["inspection_required"] = True
                job["rework_risk"] = round(min(0.95, job["rework_risk"] + 0.08), 2)

        min_duration = min(processing_times[job_id].values())
        latest_feasible_start = max(0, recovery_horizon - min_duration)
        if job["release_slot"] > latest_feasible_start:
            job["release_slot"] = latest_feasible_start
        job["due_slot"] = max(job["due_slot"], job["release_slot"] + 1)

        remaining_jobs.append(job)

    remaining_job_ids = {job["job_id"] for job in remaining_jobs}
    updated["jobs"] = remaining_jobs
    updated["processing_times"] = {
        job_id: processing_times[job_id]
        for job_id in remaining_job_ids
    }
    updated["precedence"] = [
        (predecessor, successor)
        for predecessor, successor in updated["precedence"]
        if predecessor in remaining_job_ids and successor in remaining_job_ids
    ]
    updated["metadata"]["name"] = f"{instance['metadata']['name']}_{scenario['scenario_id']}"
    updated["metadata"]["parent_name"] = instance["metadata"]["name"]
    updated["metadata"]["remaining_jobs"] = len(remaining_jobs)

    recovery_state = {
        "completed_jobs": sorted(completed_jobs),
        "in_flight_jobs": sorted(in_flight_jobs),
        "remaining_jobs": sorted(remaining_job_ids),
    }
    return updated, recovery_state


def _policy_score(evaluation: dict[str, Any], policy: str) -> float:
    if policy == "quality_first":
        return (
            evaluation["objective_score"]
            + evaluation["inspection_lateness"] * 8.0
            + evaluation["constraint_violation_count"] * 35.0
            + evaluation["waiting_time"] * 1.0
        )
    if policy == "throughput_first":
        return (
            evaluation["makespan"] * 8.0
            + evaluation["waiting_time"] * 1.4
            + evaluation["constraint_violation_count"] * 45.0
            + evaluation["inspection_lateness"] * 4.0
        )
    return (
        evaluation["objective_score"]
        + evaluation["inspection_lateness"] * 5.5
        + evaluation["constraint_violation_count"] * 40.0
    )


def recovery_planner_agent(
    recovery_instance: dict[str, Any],
    scenario: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    policy = scenario["policy"]
    qubo_weights = None
    if policy == "quality_first":
        qubo_weights = {"inspection": 6.5, "precedence": 34.0, "waiting": 1.0}
    elif policy == "throughput_first":
        qubo_weights = {"completion": 1.6, "waiting": 0.6, "inspection": 3.0}

    candidates: list[dict[str, Any]] = []
    solver_runs = [
        ("greedy_reactive", lambda: run_greedy(recovery_instance)),
        (
            "classical_sa_reactive",
            lambda: run_simulated_annealing(
                recovery_instance,
                iterations=500 + recovery_instance["metadata"]["remaining_jobs"] * 80,
                seed=recovery_instance["metadata"]["seed"] + 401,
            ),
        ),
        (
            "random_search_reactive",
            lambda: run_random_search(
                recovery_instance,
                iterations=180 + recovery_instance["metadata"]["remaining_jobs"] * 18,
                seed=recovery_instance["metadata"]["seed"] + 301,
            ),
        ),
    ]

    for method, solver in solver_runs:
        started_at = time.perf_counter()
        solution = solver()
        runtime = time.perf_counter() - started_at
        evaluation = evaluate_solution(recovery_instance, solution)
        candidates.append(
            {
                "method": method,
                "solution": solution,
                "evaluation": evaluation,
                "runtime_seconds": round(runtime, 6),
                "selection_score": round(_policy_score(evaluation, policy), 3),
                "solver_family": "classical",
            }
        )

    qubo_model = build_qubo(recovery_instance, weights=qubo_weights)
    started_at = time.perf_counter()
    qubo_solution = solve_qubo(
        recovery_instance,
        qubo_model,
        restarts=5 if recovery_instance["metadata"]["remaining_jobs"] >= 6 else 4,
        iterations=1600 if recovery_instance["metadata"]["remaining_jobs"] >= 6 else 1100,
        seed=recovery_instance["metadata"]["seed"] + 501,
    )
    qubo_runtime = time.perf_counter() - started_at
    qubo_evaluation = evaluate_solution(recovery_instance, qubo_solution)
    candidates.append(
        {
            "method": "qubo_recovery",
            "solution": qubo_solution,
            "evaluation": qubo_evaluation,
            "runtime_seconds": round(qubo_runtime, 6),
            "selection_score": round(_policy_score(qubo_evaluation, policy), 3),
            "solver_family": "quantum_inspired",
            "qubo_variables": qubo_model["metadata"]["num_variables"],
            "qubo_terms": qubo_model["metadata"]["num_terms"],
        }
    )

    chosen = min(candidates, key=lambda item: (item["selection_score"], item["evaluation"]["objective_score"]))
    return chosen["solution"], chosen["evaluation"], chosen, candidates


def validation_agent_review(
    base_solution: dict[str, Any],
    recovery_solution: dict[str, Any],
    recovery_evaluation: dict[str, Any],
    fallback_evaluation: dict[str, Any],
    recovery_state: dict[str, Any],
    scenario: dict[str, Any],
) -> dict[str, Any]:
    remaining_jobs = recovery_state["remaining_jobs"]
    unchanged_jobs = 0
    for job_id in remaining_jobs:
        original_assignment = base_solution["assignments"].get(job_id)
        recovered_assignment = recovery_solution["assignments"].get(job_id)
        if not original_assignment or not recovered_assignment:
            continue
        if (
            original_assignment["machine_id"] == recovered_assignment["machine_id"]
            and abs(original_assignment["start"] - recovered_assignment["start"]) <= 1
        ):
            unchanged_jobs += 1

    schedule_stability = unchanged_jobs / max(1, len(remaining_jobs))
    time_to_recovery = max(0, recovery_evaluation["makespan"] - int(scenario["disruption_slot"]))
    quality_guard_pass = (
        recovery_evaluation["inspection_lateness"] <= fallback_evaluation["inspection_lateness"]
        and recovery_evaluation["constraint_violation_count"] <= fallback_evaluation["constraint_violation_count"]
    )

    return {
        "time_to_recovery": time_to_recovery,
        "schedule_stability": round(schedule_stability, 3),
        "recovery_gain": round(fallback_evaluation["objective_score"] - recovery_evaluation["objective_score"], 3),
        "quality_guard_pass": quality_guard_pass,
        "human_intervention_rate": 0.0,
        "throughput_per_slot": round(len(remaining_jobs) / max(1, time_to_recovery), 3),
    }


def run_self_healing_harness(
    instance: dict[str, Any],
    base_solution: dict[str, Any],
    base_evaluation: dict[str, Any],
) -> dict[str, Any]:
    disruption_slot = max(1, instance["metadata"]["time_slots"] // 2)
    qc_review = qc_agent_review(instance, base_evaluation, disruption_slot)
    scenarios = harness_agent_generate_scenarios(instance, qc_review)

    scenario_results: list[dict[str, Any]] = []
    recovery_visuals: list[dict[str, Any]] = []
    auto_patch_count = 0

    for scenario in scenarios:
        recovery_instance, recovery_state = reframing_agent_apply(instance, base_evaluation, scenario)
        fallback_solution = run_greedy(recovery_instance)
        fallback_evaluation = evaluate_solution(recovery_instance, fallback_solution)

        chosen_solution, chosen_evaluation, chosen_run, candidate_rows = recovery_planner_agent(
            recovery_instance,
            scenario,
        )
        validation = validation_agent_review(
            base_solution,
            chosen_solution,
            chosen_evaluation,
            fallback_evaluation,
            recovery_state,
            scenario,
        )
        auto_patch_applied = False

        if not validation["quality_guard_pass"] or validation["recovery_gain"] <= 0:
            patched_scenario = {**scenario, "policy": "quality_first"}
            patched_solution, patched_evaluation, patched_run, patched_candidates = recovery_planner_agent(
                recovery_instance,
                patched_scenario,
            )
            patched_validation = validation_agent_review(
                base_solution,
                patched_solution,
                patched_evaluation,
                fallback_evaluation,
                recovery_state,
                patched_scenario,
            )
            if patched_validation["recovery_gain"] > validation["recovery_gain"] or patched_validation["quality_guard_pass"]:
                scenario = patched_scenario
                chosen_solution = patched_solution
                chosen_evaluation = patched_evaluation
                chosen_run = patched_run
                candidate_rows = patched_candidates
                validation = patched_validation
                auto_patch_applied = True
                auto_patch_count += 1

        scenario_results.append(
            {
                "benchmark": instance["metadata"]["name"],
                "scenario_id": scenario["scenario_id"],
                "event_type": scenario["type"],
                "policy": scenario["policy"],
                "selected_method": chosen_run["method"],
                "solver_family": chosen_run["solver_family"],
                "objective_score": chosen_evaluation["objective_score"],
                "constraint_violation_count": chosen_evaluation["constraint_violation_count"],
                "makespan": chosen_evaluation["makespan"],
                "waiting_time": chosen_evaluation["waiting_time"],
                "inspection_lateness": chosen_evaluation["inspection_lateness"],
                "time_to_recovery": validation["time_to_recovery"],
                "schedule_stability": validation["schedule_stability"],
                "recovery_gain": validation["recovery_gain"],
                "quality_guard_pass": validation["quality_guard_pass"],
                "throughput_per_slot": validation["throughput_per_slot"],
                "auto_patch_applied": auto_patch_applied,
                "runtime_seconds": chosen_run["runtime_seconds"],
                "candidate_count": len(candidate_rows),
            }
        )
        recovery_visuals.append(
            {
                "scenario_id": scenario["scenario_id"],
                "instance": recovery_instance,
                "evaluation": chosen_evaluation,
                "selected_method": chosen_run["method"],
            }
        )

    return {
        "qc_review": qc_review,
        "scenario_results": scenario_results,
        "auto_patch_count": auto_patch_count,
        "recovery_visuals": recovery_visuals,
    }
