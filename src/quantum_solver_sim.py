from __future__ import annotations

import math
import random
from typing import Any

from classical_baselines import run_greedy


def _state_energy(state: dict[str, int], qubo_model: dict[str, Any]) -> float:
    qubo = qubo_model["qubo"]
    active_options = list(state.values())
    total = 0.0
    for option_id in active_options:
        total += qubo.get((option_id, option_id), 0.0)
    for left_index in range(len(active_options)):
        for right_index in range(left_index + 1, len(active_options)):
            left = active_options[left_index]
            right = active_options[right_index]
            key = (left, right) if left <= right else (right, left)
            total += qubo.get(key, 0.0)
    return total


def _random_state(job_to_options: dict[str, list[int]], rng: random.Random) -> dict[str, int]:
    return {job_id: rng.choice(options) for job_id, options in job_to_options.items()}


def _solution_to_state(
    solution: dict[str, Any],
    qubo_model: dict[str, Any],
) -> dict[str, int]:
    option_lookup = {
        (variable["job_id"], variable["machine_id"], variable["start"]): variable["option_id"]
        for variable in qubo_model["variables"]
    }
    fallback_options = {job_id: options[0] for job_id, options in qubo_model["job_to_options"].items()}
    state: dict[str, int] = {}
    for job_id, assignment in solution["assignments"].items():
        key = (job_id, assignment["machine_id"], assignment["start"])
        state[job_id] = option_lookup.get(key, fallback_options[job_id])
    return state


def _state_to_solution(state: dict[str, int], qubo_model: dict[str, Any]) -> dict[str, Any]:
    variables = qubo_model["variables"]
    assignments = {}
    for job_id, option_id in state.items():
        variable = variables[option_id]
        assignments[job_id] = {"machine_id": variable["machine_id"], "start": variable["start"]}
    return {"assignments": assignments}


def solve_qubo(
    instance: dict[str, Any],
    qubo_model: dict[str, Any],
    *,
    restarts: int = 5,
    iterations: int = 1800,
    seed: int = 101,
) -> dict[str, Any]:
    rng = random.Random(seed)
    job_to_options = qubo_model["job_to_options"]
    job_ids = sorted(job_to_options)
    greedy_solution = run_greedy(instance)
    best_state = _solution_to_state(greedy_solution, qubo_model)
    best_energy = _state_energy(best_state, qubo_model)
    accepted_moves = 0

    for restart in range(restarts):
        current_state = best_state.copy() if restart == 0 else _random_state(job_to_options, rng)
        current_energy = _state_energy(current_state, qubo_model)
        local_best_state = current_state.copy()
        local_best_energy = current_energy

        for step in range(iterations):
            temperature = 6.0 * ((0.03 / 6.0) ** (step / max(1, iterations - 1)))
            job_id = rng.choice(job_ids)
            options = job_to_options[job_id]
            current_option = current_state[job_id]
            candidate_choices = [option for option in options if option != current_option]
            if not candidate_choices:
                continue
            proposed_option = rng.choice(candidate_choices)
            candidate_state = dict(current_state)
            candidate_state[job_id] = proposed_option
            candidate_energy = _state_energy(candidate_state, qubo_model)
            delta = candidate_energy - current_energy

            if delta <= 0 or rng.random() < math.exp(-delta / max(temperature, 1e-9)):
                current_state = candidate_state
                current_energy = candidate_energy
                accepted_moves += 1
                if current_energy < local_best_energy:
                    local_best_state = current_state.copy()
                    local_best_energy = current_energy

        if local_best_energy < best_energy:
            best_state = local_best_state
            best_energy = local_best_energy

    best_solution = _state_to_solution(best_state, qubo_model)
    best_solution["meta"] = {
        "solver": "qubo_one_hot_simulated_annealing",
        "restarts": restarts,
        "iterations": iterations,
        "accepted_moves": accepted_moves,
        "energy": round(best_energy, 3),
    }
    return best_solution
