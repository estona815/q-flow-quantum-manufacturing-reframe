# Demo Video Script

## Target Length

2 to 3 minutes

## Opening

Hello, I am Kwon Jun from Korea Polytechnics Seoul Jeong-su Campus. This project is Quantum Manufacturing Reframe, a student-built prototype that turns manufacturing scheduling into a QUBO-style optimization problem and adds a self-healing agent loop for quality-event recovery.

## Problem

Manufacturing scheduling is not only about assigning jobs to machines. In real settings, inspection delays, machine outages, rework waves, and setup costs all interact. Students usually struggle to demonstrate this complexity in a short, reproducible project.

## Solution

This repository provides a local Python prototype that generates synthetic scheduling data, runs classical baselines and a quantum-inspired solver, compares the results, and then simulates recovery after quality incidents.

## What To Show On Screen

1. Open the repository README and point out the project summary.
2. Show `python3 src/main.py` running successfully.
3. Open `outputs/comparison_report.md` and mention the classical versus quantum-inspired benchmark table.
4. Open `outputs/agent_harness_report.md` and explain that the system reacts to outage and inspection events.
5. Show one or two SVG figures from the `figures/` folder.

## Key Talking Points

- The project is reproducible and standard-library-first.
- It does not overclaim quantum advantage; it compares methods honestly.
- The self-healing agent loop is the main product story, because it connects sensing, reframing, recovery, validation, and reporting.
- The same prototype can be reframed for optimization, AI learning, and AI workflow competitions.

## Closing

Quantum Manufacturing Reframe shows how a student project can use AI not only to write code faster, but to structure experiments, generate evidence, and prepare evaluator-friendly submission materials with clear limitations and reproducible outputs.
