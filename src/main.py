from __future__ import annotations

import csv
import time
from pathlib import Path
from typing import Any

from classical_baselines import run_greedy, run_random_search, run_simulated_annealing
from data_generator import generate_instance, save_instance_csv
from evaluator import evaluate_solution
from qubo_builder import build_qubo
from quantum_solver_sim import solve_qubo
from self_healing_agents import run_self_healing_harness
from visualize import write_gantt_svg


BENCHMARKS = [
    {"name": "small", "num_jobs": 4, "num_machines": 2, "time_slots": 4, "seed": 17},
    {"name": "medium", "num_jobs": 8, "num_machines": 3, "time_slots": 6, "seed": 29},
    {"name": "large", "num_jobs": 12, "num_machines": 4, "time_slots": 8, "seed": 43},
]


def _ensure_dirs(root: Path) -> None:
    for relative in ["outputs", "figures", "outputs/submission"]:
        (root / relative).mkdir(parents=True, exist_ok=True)


def _result_row(
    instance: dict[str, Any],
    qubo_model: dict[str, Any],
    method: str,
    evaluation: dict[str, Any],
    runtime_seconds: float,
) -> dict[str, Any]:
    metadata = instance["metadata"]
    return {
        "problem_scale": metadata["name"],
        "num_jobs": metadata["num_jobs"],
        "num_machines": metadata["num_machines"],
        "time_slots": metadata["time_slots"],
        "method": method,
        "objective_score": evaluation["objective_score"],
        "constraint_violation_count": evaluation["constraint_violation_count"],
        "makespan": evaluation["makespan"],
        "waiting_time": evaluation["waiting_time"],
        "machine_idle_time": evaluation["machine_idle_time"],
        "inspection_lateness": evaluation["inspection_lateness"],
        "setup_cost": evaluation["setup_cost"],
        "runtime_seconds": round(runtime_seconds, 6),
        "qubo_variables": qubo_model["metadata"]["num_variables"],
        "qubo_terms": qubo_model["metadata"]["num_terms"],
    }


def _write_csv(output_path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _format_table(rows: list[dict[str, Any]], keys: list[str]) -> str:
    headers = "| " + " | ".join(keys) + " |"
    separator = "| " + " | ".join(["---"] * len(keys)) + " |"
    body = [
        "| " + " | ".join(str(row[key]) for key in keys) + " |"
        for row in rows
    ]
    return "\n".join([headers, separator, *body])


def _write_report(
    output_path: Path,
    benchmark_summaries: list[dict[str, Any]],
    growth_rows: list[dict[str, Any]],
    baseline_rows: list[dict[str, Any]],
    quantum_rows: list[dict[str, Any]],
) -> None:
    best_rows = []
    for summary in benchmark_summaries:
        candidates = summary["baseline_rows"] + [summary["quantum_row"]]
        best = min(candidates, key=lambda row: row["objective_score"])
        best_rows.append(
            {
                "problem_scale": summary["name"],
                "best_method": best["method"],
                "objective_score": best["objective_score"],
                "makespan": best["makespan"],
                "waiting_time": best["waiting_time"],
                "constraint_violation_count": best["constraint_violation_count"],
            }
        )

    sections = [
        "# Comparison Report",
        "",
        "## 1. 문제 크기별 최고 성능 요약",
        "",
        _format_table(
            best_rows,
            ["problem_scale", "best_method", "objective_score", "makespan", "waiting_time", "constraint_violation_count"],
        ),
        "",
        "## 2. 고전 baseline 결과",
        "",
        _format_table(
            baseline_rows,
            ["problem_scale", "method", "objective_score", "makespan", "waiting_time", "constraint_violation_count", "runtime_seconds"],
        ),
        "",
        "## 3. 양자영감 QUBO 결과",
        "",
        _format_table(
            quantum_rows,
            ["problem_scale", "method", "objective_score", "makespan", "waiting_time", "constraint_violation_count", "runtime_seconds"],
        ),
        "",
        "## 4. QUBO 스케일링 관찰",
        "",
        _format_table(growth_rows, ["problem_scale", "num_jobs", "num_machines", "time_slots", "qubo_variables", "qubo_terms"]),
        "",
        "변수 수는 대략 `O(|Jobs| x |Machines| x |TimeSlots|)`로 늘어나고, 겹침/선후 제약의 쌍대 항 때문에 QUBO 항 수는 그보다 빠르게 증가합니다.",
        "",
        "## 5. 해석",
        "",
        "- Greedy는 항상 빠르지만 혼잡도가 올라가면 waiting과 inspection lateness가 커질 수 있습니다.",
        "- Classical simulated annealing은 우선순위 기반 decoder를 반복 개선해 안정적인 기준선을 제공합니다.",
        "- Quantum-inspired solver는 QUBO energy를 직접 최소화하므로 제약을 강하게 반영할 수 있지만, 현재 구현은 one-hot simulated annealing 수준의 프로토타입입니다.",
        "- Sponsor Platform 연동 시에는 현재의 `job-machine-time` 변수와 penalty 계수를 그대로 adapter layer에 전달할 수 있습니다.",
    ]
    output_path.write_text("\n".join(sections), encoding="utf-8")


def _write_agent_report(
    output_path: Path,
    agent_rows: list[dict[str, Any]],
) -> None:
    if not agent_rows:
        return

    best_rows = []
    for benchmark in sorted({row["benchmark"] for row in agent_rows}):
        benchmark_rows = [row for row in agent_rows if row["benchmark"] == benchmark]
        best = min(
            benchmark_rows,
            key=lambda row: (
                -float(row["quality_guard_pass"]),
                -row["recovery_gain"],
                row["objective_score"],
            ),
        )
        best_rows.append(
            {
                "benchmark": benchmark,
                "scenario_id": best["scenario_id"],
                "selected_method": best["selected_method"],
                "policy": best["policy"],
                "objective_score": best["objective_score"],
                "time_to_recovery": best["time_to_recovery"],
                "quality_guard_pass": best["quality_guard_pass"],
            }
        )

    sections = [
        "# Agent Harness Report",
        "",
        "## 1. Benchmark별 대표 복구 결과",
        "",
        _format_table(
            best_rows,
            ["benchmark", "scenario_id", "selected_method", "policy", "objective_score", "time_to_recovery", "quality_guard_pass"],
        ),
        "",
        "## 2. 전체 시나리오 결과",
        "",
        _format_table(
            agent_rows,
            [
                "benchmark",
                "scenario_id",
                "event_type",
                "policy",
                "selected_method",
                "objective_score",
                "inspection_lateness",
                "time_to_recovery",
                "schedule_stability",
                "recovery_gain",
                "quality_guard_pass",
                "auto_patch_applied",
            ],
        ),
        "",
        "## 3. 해석",
        "",
        "- QC Agent는 병목 설비와 고위험 작업을 먼저 식별하고, 상황에 따라 quality-first 또는 balanced 정책을 선택합니다.",
        "- Recovery Planner Agent는 고전 solver와 QUBO solver를 모두 호출한 뒤 정책 점수로 최종 해를 고릅니다.",
        "- Validation Agent가 fallback보다 나쁜 경우 Harness Agent가 자동으로 `quality_first` patch를 적용해 한 번 더 복구를 시도합니다.",
        "- 이 구조 덕분에 프로젝트가 단순 스케줄러가 아니라 `sense -> reframe -> recover -> validate -> learn` 루프로 설명됩니다.",
    ]
    output_path.write_text("\n".join(sections), encoding="utf-8")


def _write_submission_summary(
    output_path: Path,
    baseline_rows: list[dict[str, Any]],
    quantum_rows: list[dict[str, Any]],
    agent_rows: list[dict[str, Any]],
) -> None:
    best_baseline = min(baseline_rows, key=lambda row: row["objective_score"])
    best_quantum = min(quantum_rows, key=lambda row: row["objective_score"])
    best_agent = (
        max(
            agent_rows,
            key=lambda row: (
                float(row["quality_guard_pass"]),
                row["recovery_gain"],
                -row["objective_score"],
            ),
        )
        if agent_rows
        else None
    )

    sections = [
        "# Submission Summary",
        "",
        "## 핵심 포지셔닝",
        "",
        "이 프로젝트는 제조라인 스케줄링을 QUBO로 재정의하는 데서 멈추지 않고, 품질 이벤트가 발생했을 때 여러 agent가 자동으로 QC, 재문제화, 복구, 검증, 하네스 patch를 수행하는 self-healing manufacturing prototype으로 확장했다.",
        "",
        "## 대표 수치",
        "",
        f"- Best classical benchmark: `{best_baseline['method']}` on `{best_baseline['problem_scale']}` with objective `{best_baseline['objective_score']}`",
        f"- Best quantum-inspired benchmark: `{best_quantum['method']}` on `{best_quantum['problem_scale']}` with objective `{best_quantum['objective_score']}`",
    ]
    if best_agent is not None:
        sections.append(
            f"- Best agent recovery: `{best_agent['selected_method']}` on `{best_agent['benchmark']} / {best_agent['scenario_id']}` with recovery gain `{best_agent['recovery_gain']}`"
        )

    sections.extend(
        [
            "",
            "## 제출 직전 체크 포인트",
            "",
            "- 예선 문서: `proposal/05_final_proposal_draft.md`",
            "- 발표 아웃라인: `docs/final_presentation_outline.md`",
            "- 심사 전략: `docs/judging_strategy.md`",
            "- 에이전트 구조 설명: `docs/agent_architecture.md`",
            "- 비교 결과: `outputs/comparison_report.md`, `outputs/agent_harness_report.md`",
            "- 검증 명령: `python3 -m compileall src`, `python3 src/main.py`, `python3 -m json.tool notebooks/demo_pipeline.ipynb >/dev/null`",
        ]
    )
    output_path.write_text("\n".join(sections), encoding="utf-8")


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    _ensure_dirs(root)

    baseline_rows: list[dict[str, Any]] = []
    quantum_rows: list[dict[str, Any]] = []
    agent_rows: list[dict[str, Any]] = []
    growth_rows: list[dict[str, Any]] = []
    benchmark_summaries: list[dict[str, Any]] = []

    for config in BENCHMARKS:
        instance = generate_instance(
            config["num_jobs"],
            config["num_machines"],
            config["time_slots"],
            seed=config["seed"],
            name=config["name"],
        )
        if config["name"] == "medium":
            save_instance_csv(instance, root / "outputs" / "sample_dataset.csv")

        qubo_model = build_qubo(instance)
        growth_rows.append(
            {
                "problem_scale": config["name"],
                "num_jobs": config["num_jobs"],
                "num_machines": config["num_machines"],
                "time_slots": config["time_slots"],
                "qubo_variables": qubo_model["metadata"]["num_variables"],
                "qubo_terms": qubo_model["metadata"]["num_terms"],
            }
        )

        local_baselines = []
        baseline_specs = [
            ("greedy", lambda: run_greedy(instance)),
            ("random_search", lambda: run_random_search(instance, iterations=200 + config["num_jobs"] * 12, seed=config["seed"] + 100)),
            ("classical_sa", lambda: run_simulated_annealing(instance, iterations=700 + config["num_jobs"] * 90, seed=config["seed"] + 200)),
        ]
        for method, solver in baseline_specs:
            start = time.perf_counter()
            solution = solver()
            runtime = time.perf_counter() - start
            evaluation = evaluate_solution(instance, solution)
            row = _result_row(instance, qubo_model, method, evaluation, runtime)
            baseline_rows.append(row)
            local_baselines.append((row, evaluation, solution))

        start = time.perf_counter()
        quantum_solution = solve_qubo(
            instance,
            qubo_model,
            restarts=4 if config["num_jobs"] <= 8 else 6,
            iterations=1400 if config["num_jobs"] <= 8 else 2200,
            seed=config["seed"] + 300,
        )
        quantum_runtime = time.perf_counter() - start
        quantum_evaluation = evaluate_solution(instance, quantum_solution)
        quantum_row = _result_row(instance, qubo_model, "qubo_annealing", quantum_evaluation, quantum_runtime)
        quantum_rows.append(quantum_row)

        best_baseline_row, best_baseline_eval, best_baseline_solution = min(
            local_baselines,
            key=lambda item: item[0]["objective_score"],
        )
        write_gantt_svg(
            instance,
            best_baseline_eval,
            root / "figures" / f"{config['name']}_{best_baseline_row['method']}.svg",
            title=f"{config['name']} best classical: {best_baseline_row['method']}",
        )
        write_gantt_svg(
            instance,
            quantum_evaluation,
            root / "figures" / f"{config['name']}_qubo_annealing.svg",
            title=f"{config['name']} quantum-inspired: qubo_annealing",
        )

        harness_result = run_self_healing_harness(
            instance,
            best_baseline_solution,
            best_baseline_eval,
        )
        agent_rows.extend(harness_result["scenario_results"])
        for visual in harness_result["recovery_visuals"]:
            write_gantt_svg(
                visual["instance"],
                visual["evaluation"],
                root / "figures" / f"{config['name']}_{visual['scenario_id']}_{visual['selected_method']}.svg",
                title=f"{config['name']} recovery: {visual['scenario_id']} / {visual['selected_method']}",
            )

        benchmark_summaries.append(
            {
                "name": config["name"],
                "baseline_rows": [row for row, _, _ in local_baselines],
                "quantum_row": quantum_row,
            }
        )

    _write_csv(root / "outputs" / "baseline_results.csv", baseline_rows)
    _write_csv(root / "outputs" / "quantum_results.csv", quantum_rows)
    _write_csv(root / "outputs" / "agent_recovery_results.csv", agent_rows)
    _write_report(root / "outputs" / "comparison_report.md", benchmark_summaries, growth_rows, baseline_rows, quantum_rows)
    _write_agent_report(root / "outputs" / "agent_harness_report.md", agent_rows)
    _write_submission_summary(
        root / "outputs" / "submission_summary.md",
        baseline_rows,
        quantum_rows,
        agent_rows,
    )

    print("Generated benchmark artifacts:")
    print(f"- {root / 'outputs' / 'sample_dataset.csv'}")
    print(f"- {root / 'outputs' / 'baseline_results.csv'}")
    print(f"- {root / 'outputs' / 'quantum_results.csv'}")
    print(f"- {root / 'outputs' / 'agent_recovery_results.csv'}")
    print(f"- {root / 'outputs' / 'comparison_report.md'}")
    print(f"- {root / 'outputs' / 'agent_harness_report.md'}")
    print(f"- {root / 'outputs' / 'submission_summary.md'}")
    print(f"- {root / 'figures'}")


if __name__ == "__main__":
    main()
