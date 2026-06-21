from __future__ import annotations

from itertools import combinations
from typing import Any


DEFAULT_QUBO_WEIGHTS = {
    "assignment": 24.0,
    "overlap": 36.0,
    "precedence": 32.0,
    "completion": 1.25,
    "waiting": 0.8,
    "inspection": 4.0,
    "setup": 0.5,
}


def _add_term(qubo: dict[tuple[int, int], float], left: int, right: int, value: float) -> None:
    key = (left, right) if left <= right else (right, left)
    qubo[key] = qubo.get(key, 0.0) + value


def build_qubo(
    instance: dict[str, Any],
    *,
    weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    weights = {**DEFAULT_QUBO_WEIGHTS, **(weights or {})}
    horizon = instance["metadata"]["time_slots"]
    jobs = {job["job_id"]: job for job in instance["jobs"]}
    qubo: dict[tuple[int, int], float] = {}
    variables: list[dict[str, Any]] = []
    job_to_options: dict[str, list[int]] = {job_id: [] for job_id in jobs}
    machine_to_options: dict[str, list[int]] = {machine["machine_id"]: [] for machine in instance["machines"]}

    for job_id, job in jobs.items():
        for machine_id, duration in instance["processing_times"][job_id].items():
            latest_start = horizon - duration
            for start in range(job["release_slot"], latest_start + 1):
                option_id = len(variables)
                variable = {
                    "option_id": option_id,
                    "job_id": job_id,
                    "machine_id": machine_id,
                    "start": start,
                    "duration": duration,
                    "finish": start + duration,
                    "product_family": job["product_family"],
                    "inspection_required": job["inspection_required"],
                    "due_slot": job["due_slot"],
                    "release_slot": job["release_slot"],
                }
                variables.append(variable)
                job_to_options[job_id].append(option_id)
                machine_to_options[machine_id].append(option_id)

                completion_cost = variable["finish"] * weights["completion"]
                waiting_cost = max(0, start - job["release_slot"]) * weights["waiting"]
                inspection_cost = (
                    max(0, variable["finish"] - job["due_slot"]) * weights["inspection"]
                    if job["inspection_required"]
                    else 0.0
                )
                _add_term(qubo, option_id, option_id, completion_cost + waiting_cost + inspection_cost)

    for options in job_to_options.values():
        for option_id in options:
            _add_term(qubo, option_id, option_id, -weights["assignment"])
        for left, right in combinations(options, 2):
            _add_term(qubo, left, right, 2.0 * weights["assignment"])

    for machine_id, options in machine_to_options.items():
        for left, right in combinations(options, 2):
            left_var = variables[left]
            right_var = variables[right]
            if left_var["job_id"] == right_var["job_id"]:
                continue

            overlap = not (
                left_var["finish"] <= right_var["start"] or right_var["finish"] <= left_var["start"]
            )
            if overlap:
                _add_term(qubo, left, right, weights["overlap"])
            elif left_var["product_family"] != right_var["product_family"]:
                _add_term(qubo, left, right, weights["setup"])

    for predecessor, successor in instance["precedence"]:
        for left in job_to_options[predecessor]:
            pred_finish = variables[left]["finish"]
            for right in job_to_options[successor]:
                succ_start = variables[right]["start"]
                if succ_start < pred_finish:
                    _add_term(qubo, left, right, weights["precedence"])

    quadratic_terms = sum(1 for (left, right) in qubo if left != right)
    return {
        "qubo": qubo,
        "variables": variables,
        "job_to_options": job_to_options,
        "machine_to_options": machine_to_options,
        "weights": weights,
        "metadata": {
            "num_variables": len(variables),
            "num_terms": len(qubo),
            "num_quadratic_terms": quadratic_terms,
            "horizon": horizon,
        },
    }
