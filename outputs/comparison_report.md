# Comparison Report

## 1. 문제 크기별 최고 성능 요약

| problem_scale | best_method | objective_score | makespan | waiting_time | constraint_violation_count |
| --- | --- | --- | --- | --- | --- |
| small | random_search | 26.0 | 4 | 0 | 0 |
| medium | random_search | 92.0 | 6 | 2 | 1 |
| large | random_search | 79.5 | 7 | 5 | 0 |

## 2. 고전 baseline 결과

| problem_scale | method | objective_score | makespan | waiting_time | constraint_violation_count | runtime_seconds |
| --- | --- | --- | --- | --- | --- | --- |
| small | greedy | 27.5 | 4 | 0 | 0 | 0.000109 |
| small | random_search | 26.0 | 4 | 0 | 0 | 0.009348 |
| small | classical_sa | 26.0 | 4 | 0 | 0 | 0.081998 |
| medium | greedy | 142.0 | 6 | 2 | 2 | 5.7e-05 |
| medium | random_search | 92.0 | 6 | 2 | 1 | 0.02248 |
| medium | classical_sa | 92.0 | 6 | 2 | 1 | 0.101957 |
| large | greedy | 137.0 | 8 | 6 | 1 | 9.6e-05 |
| large | random_search | 79.5 | 7 | 5 | 0 | 0.043988 |
| large | classical_sa | 79.5 | 7 | 5 | 0 | 0.19709 |

## 3. 양자영감 QUBO 결과

| problem_scale | method | objective_score | makespan | waiting_time | constraint_violation_count | runtime_seconds |
| --- | --- | --- | --- | --- | --- | --- |
| small | qubo_annealing | 27.5 | 4 | 0 | 0 | 0.026933 |
| medium | qubo_annealing | 100.5 | 6 | 5 | 1 | 0.044075 |
| large | qubo_annealing | 87.0 | 8 | 6 | 0 | 0.19886 |

## 4. QUBO 스케일링 관찰

| problem_scale | num_jobs | num_machines | time_slots | qubo_variables | qubo_terms |
| --- | --- | --- | --- | --- | --- |
| small | 4 | 2 | 4 | 23 | 175 |
| medium | 8 | 3 | 6 | 83 | 1661 |
| large | 12 | 4 | 8 | 184 | 5475 |

변수 수는 대략 `O(|Jobs| x |Machines| x |TimeSlots|)`로 늘어나고, 겹침/선후 제약의 쌍대 항 때문에 QUBO 항 수는 그보다 빠르게 증가합니다.

## 5. 해석

- Greedy는 항상 빠르지만 혼잡도가 올라가면 waiting과 inspection lateness가 커질 수 있습니다.
- Classical simulated annealing은 우선순위 기반 decoder를 반복 개선해 안정적인 기준선을 제공합니다.
- Quantum-inspired solver는 QUBO energy를 직접 최소화하므로 제약을 강하게 반영할 수 있지만, 현재 구현은 one-hot simulated annealing 수준의 프로토타입입니다.
- Sponsor Platform 연동 시에는 현재의 `job-machine-time` 변수와 penalty 계수를 그대로 adapter layer에 전달할 수 있습니다.