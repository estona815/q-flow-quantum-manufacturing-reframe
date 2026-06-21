# Agent Harness Report

## 1. Benchmark별 대표 복구 결과

| benchmark | scenario_id | selected_method | policy | objective_score | time_to_recovery | quality_guard_pass |
| --- | --- | --- | --- | --- | --- | --- |
| large | inspection_spike | qubo_recovery | quality_first | 226.0 | 6 | True |
| medium | combined_rework_wave | qubo_recovery | balanced | 229.0 | 5 | True |
| small | inspection_spike | qubo_recovery | quality_first | 89.0 | 3 | True |

## 2. 전체 시나리오 결과

| benchmark | scenario_id | event_type | policy | selected_method | objective_score | inspection_lateness | time_to_recovery | schedule_stability | recovery_gain | quality_guard_pass | auto_patch_applied |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| small | machine_outage | machine_outage | quality_first | greedy_reactive | 47.5 | 3 | 4 | 0.0 | 0.0 | True | True |
| small | inspection_spike | inspection_spike | quality_first | qubo_recovery | 89.0 | 4 | 3 | 0.667 | 59.5 | True | False |
| medium | machine_outage | machine_outage | balanced | qubo_recovery | 198.5 | 1 | 4 | 0.2 | 110.0 | True | False |
| medium | inspection_spike | inspection_spike | quality_first | qubo_recovery | 222.0 | 8 | 5 | 0.4 | 122.5 | True | False |
| medium | combined_rework_wave | combined | balanced | qubo_recovery | 229.0 | 8 | 5 | 0.2 | 138.0 | True | False |
| large | machine_outage | machine_outage | balanced | classical_sa_reactive | 106.5 | 11 | 7 | 0.429 | 52.0 | True | False |
| large | inspection_spike | inspection_spike | quality_first | qubo_recovery | 226.0 | 4 | 6 | 0.111 | 223.0 | True | False |
| large | combined_rework_wave | combined | quality_first | qubo_recovery | 234.0 | 8 | 5 | 0.714 | 58.5 | True | False |

## 3. 해석

- QC Agent는 병목 설비와 고위험 작업을 먼저 식별하고, 상황에 따라 quality-first 또는 balanced 정책을 선택합니다.
- Recovery Planner Agent는 고전 solver와 QUBO solver를 모두 호출한 뒤 정책 점수로 최종 해를 고릅니다.
- Validation Agent가 fallback보다 나쁜 경우 Harness Agent가 자동으로 `quality_first` patch를 적용해 한 번 더 복구를 시도합니다.
- 이 구조 덕분에 프로젝트가 단순 스케줄러가 아니라 `sense -> reframe -> recover -> validate -> learn` 루프로 설명됩니다.