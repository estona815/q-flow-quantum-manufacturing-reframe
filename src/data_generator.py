from __future__ import annotations

import csv
import json
import random
from pathlib import Path
from typing import Any


def _machine_speed(machine_index: int) -> float:
    speed_profile = [0.95, 1.0, 1.1, 0.9, 1.05]
    return speed_profile[machine_index % len(speed_profile)]


def _generate_precedence(num_jobs: int, rng: random.Random) -> list[tuple[str, str]]:
    edges: set[tuple[str, str]] = set()
    for job_idx in range(1, num_jobs):
        if rng.random() < 0.45:
            parent_idx = rng.randint(max(0, job_idx - 3), job_idx - 1)
            edges.add((f"J{parent_idx}", f"J{job_idx}"))
        if job_idx >= 3 and rng.random() < 0.15:
            parent_idx = rng.randint(0, job_idx - 2)
            edges.add((f"J{parent_idx}", f"J{job_idx}"))
    return sorted(edges)


def generate_instance(
    num_jobs: int,
    num_machines: int,
    time_slots: int,
    *,
    seed: int = 7,
    name: str = "benchmark",
) -> dict[str, Any]:
    rng = random.Random(seed)
    machine_ids = [f"M{idx}" for idx in range(num_machines)]
    product_families = ["A", "B", "C"]

    while True:
        machines = []
        jobs = []
        processing_times: dict[str, dict[str, int]] = {}
        total_min_work = 0

        for machine_index, machine_id in enumerate(machine_ids):
            machines.append(
                {
                    "machine_id": machine_id,
                    "station_name": f"Cell-{machine_index + 1}",
                    "speed_factor": _machine_speed(machine_index),
                }
            )

        for job_index in range(num_jobs):
            job_id = f"J{job_index}"
            release_slot = rng.randint(0, max(0, time_slots // 4))
            capable_count = min(num_machines, 2 if num_machines > 1 else 1)
            if num_machines > 2 and rng.random() < 0.65:
                capable_count = rng.randint(2, num_machines)
            capable_machines = sorted(rng.sample(machine_ids, capable_count))

            base_duration = rng.randint(1, max(2, min(4, time_slots // 2 + 1)))
            machine_times: dict[str, int] = {}
            for machine_id in capable_machines:
                machine_index = int(machine_id[1:])
                duration = max(
                    1,
                    min(
                        time_slots,
                        round(base_duration * _machine_speed(machine_index) + rng.uniform(-0.25, 0.75)),
                    ),
                )
                machine_times[machine_id] = duration

            fastest_duration = min(machine_times.values())
            total_min_work += fastest_duration
            inspection_required = rng.random() < 0.45
            rework_risk = round(
                min(0.55, rng.uniform(0.05, 0.22) + (0.08 if inspection_required else 0.0)),
                2,
            )
            due_slot = min(
                time_slots,
                release_slot + fastest_duration + rng.randint(max(1, time_slots // 3), max(2, time_slots // 2 + 1)),
            )

            jobs.append(
                {
                    "job_id": job_id,
                    "product_family": product_families[(job_index + rng.randint(0, 2)) % len(product_families)],
                    "release_slot": release_slot,
                    "due_slot": due_slot,
                    "inspection_required": inspection_required,
                    "rework_risk": rework_risk,
                    "priority_weight": round(1.0 + rng.uniform(-0.15, 0.25), 2),
                }
            )
            processing_times[job_id] = machine_times

        capacity = num_machines * time_slots
        if total_min_work <= int(capacity * 0.8):
            break

    precedence = _generate_precedence(num_jobs, rng)
    inspection_buffer_slots = max(1, time_slots // 4)

    return {
        "metadata": {
            "name": name,
            "seed": seed,
            "num_jobs": num_jobs,
            "num_machines": num_machines,
            "time_slots": time_slots,
        },
        "machines": machines,
        "jobs": jobs,
        "processing_times": processing_times,
        "precedence": precedence,
        "inspection_buffer_slots": inspection_buffer_slots,
        "setup_penalty": 1.0,
    }


def save_instance_csv(instance: dict[str, Any], output_path: str | Path) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    job_lookup = {job["job_id"]: job for job in instance["jobs"]}
    predecessor_map: dict[str, list[str]] = {job_id: [] for job_id in job_lookup}
    for predecessor, successor in instance["precedence"]:
        predecessor_map[successor].append(predecessor)

    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=[
                "instance_name",
                "job_id",
                "product_family",
                "release_slot",
                "due_slot",
                "inspection_required",
                "rework_risk",
                "predecessors",
                "qualified_machines",
                "processing_times",
            ],
        )
        writer.writeheader()
        for job_id, job in job_lookup.items():
            writer.writerow(
                {
                    "instance_name": instance["metadata"]["name"],
                    "job_id": job_id,
                    "product_family": job["product_family"],
                    "release_slot": job["release_slot"],
                    "due_slot": job["due_slot"],
                    "inspection_required": job["inspection_required"],
                    "rework_risk": job["rework_risk"],
                    "predecessors": json.dumps(predecessor_map[job_id], ensure_ascii=False),
                    "qualified_machines": json.dumps(sorted(instance["processing_times"][job_id]), ensure_ascii=False),
                    "processing_times": json.dumps(instance["processing_times"][job_id], ensure_ascii=False),
                }
            )
