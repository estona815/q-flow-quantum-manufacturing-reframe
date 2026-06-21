# Reviewer Quickstart

## What This Repository Demonstrates

- A local manufacturing scheduling prototype that runs end to end with Python standard library tooling
- Honest benchmark comparison between classical baselines and a quantum-inspired QUBO solver
- A self-healing agent loop that reacts to quality incidents and selects a recovery policy
- Reproducible reports, CSV artifacts, and SVG visual outputs suitable for evaluation

## Fastest Review Path

1. Read [README.md](../README.md) for the project overview.
2. Open [outputs/comparison_report.md](../outputs/comparison_report.md) for the main benchmark results.
3. Open [outputs/agent_harness_report.md](../outputs/agent_harness_report.md) for recovery scenarios and agent behavior.
4. Open [docs/agent_architecture.md](agent_architecture.md) for the self-healing loop design.
5. Open [docs/ai_usage_disclosure.md](ai_usage_disclosure.md) for AI-assistance scope and responsibility boundaries.

## How To Run

```bash
cd quantum-manufacturing-reframe
python3 src/main.py
```

The prototype is standard-library-first and regenerates benchmark CSVs, Markdown summaries, and SVG figures.

## Key Validated Signals

- Best classical benchmark score: `26.0` on `small` via `random_search`
- Best quantum-inspired benchmark score: `27.5` on `small` via `qubo_annealing`
- Best recovery gain in the current harness: `223.0` on `large / inspection_spike` via `qubo_recovery`

## Why It Matters

- The repo does not claim quantum advantage without evidence.
- The project frames optimization as an explainable workflow, not just a solver demo.
- The recovery layer makes the prototype useful as a practical operations narrative for hackathons and student competitions.

## Competition Reuse Angles

- `Arm Create`: local, lightweight, reproducible optimization toolkit
- `Build the Future with AI`: student-friendly simulation and explainable learning product
- `AI use case contests`: evidence of real AI-assisted planning, coding, validation, and document packaging

## Honest Limitations

- Uses synthetic scheduling data rather than production logs
- No deployed web UI or sponsor platform adapter yet
- The agent orchestration is rule-based today, with a documented path to tool-calling agents later
