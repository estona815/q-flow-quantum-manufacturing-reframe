# Quantum Manufacturing Reframe

품질 이벤트 대응형 self-healing manufacturing을 목표로 하는 해커톤용 프로토타입입니다. 제조 작업을 `job-machine-time` 배정 문제로 바꿔 QUBO로 표현하고, 그 위에 `QC Agent -> Reframing Agent -> Recovery Planner Agent -> Validation Agent -> Harness Agent` 루프를 얹어 자동 복구까지 검증합니다.

## English Abstract

Quantum Manufacturing Reframe is a local, reproducible manufacturing scheduling prototype built for hackathon-style evaluation. It reframes `job-machine-time` assignment into a QUBO-style optimization problem, compares classical baselines against a quantum-inspired solver, and adds a self-healing agent loop that reacts to quality events such as machine outages, inspection spikes, and combined rework waves.

## Reviewer Quick Links

- English reviewer guide: [docs/reviewer_quickstart_en.md](docs/reviewer_quickstart_en.md)
- Korean AI use case write-up: [docs/national_ai_case_submission_ko.md](docs/national_ai_case_submission_ko.md)
- Short demo video script: [docs/demo_video_script_en.md](docs/demo_video_script_en.md)
- Architecture overview: [docs/agent_architecture.md](docs/agent_architecture.md)
- Benchmark report: [outputs/comparison_report.md](outputs/comparison_report.md)
- Recovery harness report: [outputs/agent_harness_report.md](outputs/agent_harness_report.md)

## 프로젝트 요약

- 산업 문제: 제조라인 작업 배치, 설비 할당, 검사 지연, 재검사 리스크, 설비 전환 비용, 설비 이벤트 이후 복구 의사결정이 동시에 얽힌 문제
- Quantum Reframing 한 줄 요약: `x_(i,m,t)` 이진 변수로 제조 스케줄링과 복구 의사결정을 QUBO로 만들고, 작은 규모에서 실행 가능성과 한계를 검증한다
- 핵심 차별점: AI agent가 품질 이벤트를 해석하고 복구 정책을 선택하며, 고전 solver와 QUBO solver를 모두 비교한 뒤 validation과 patch까지 자동화한다

## 문제 정의

프로토타입은 여러 생산 lot이 병렬 설비를 공유하는 상황을 가정합니다. 각 작업은 다음 속성을 가지며, 실행 중 설비 outage나 inspection spike가 생기면 agent가 자동으로 복구 파이프라인을 다시 돌립니다.

- 가능한 설비 집합과 설비별 처리시간
- 검사 필요 여부와 납기 성격의 `due_slot`
- 재검사 리스크 계수
- 선후관계 제약
- 제품군 전환에 따른 setup cost

평가 함수는 `makespan`, `waiting time`, `machine idle time`, `inspection lateness`, `setup cost`, `constraint violation count`를 함께 반영합니다. recovery harness는 여기에 `time-to-recovery`, `schedule stability`, `recovery gain`, `quality guard pass`를 추가로 기록합니다.

## 실행 방법

Python 표준 라이브러리만으로 실행되도록 작성했습니다.

```bash
cd quantum-manufacturing-reframe
python3 src/main.py
```

## 생성 산출물

- `outputs/sample_dataset.csv`
- `outputs/baseline_results.csv`
- `outputs/quantum_results.csv`
- `outputs/agent_recovery_results.csv`
- `outputs/comparison_report.md`
- `outputs/agent_harness_report.md`
- `outputs/submission_summary.md`
- `figures/*.svg`

## 결과 예시

기본 benchmark에서는 `random_search`가 small `26.0`, medium `92.0`, large `79.5`로 가장 좋았고, `qubo_annealing`은 각각 `27.5`, `100.5`, `87.0`을 기록했습니다. 이 수치는 "양자가 항상 더 빠르다"를 주장하기보다, QUBO 기반 접근을 같은 데이터에서 정직하게 비교 검증했다는 점에 의미가 있습니다.

추가로 self-healing harness는 `machine_outage`, `inspection_spike`, `combined_rework_wave`를 자동 생성합니다. 현재 실행에서는 medium/large의 여러 복구 시나리오에서 `qubo_recovery`가 선택되었고, small의 일부 시나리오에서는 classical reactive solver가 더 낫게 나왔습니다. 이 역시 "agent가 상황별로 solver를 고른다"는 메시지를 강화합니다.

## Agent Architecture

에이전트 구조와 OpenAI Agents SDK 확장 경로는 [docs/agent_architecture.md](docs/agent_architecture.md)에 정리했습니다. 현재 구현은 외부 API 없이도 재현 가능하도록 rule-based orchestration을 사용하고, 이후 [OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents)와 [Sandbox Agents](https://developers.openai.com/api/docs/guides/agents/sandboxes) 구조로 확장할 수 있게 설계했습니다.

## 고전 방식 vs 양자/양자영감 방식 비교

- 고전 baseline: `Greedy`, `Random Search`, `Classical Simulated Annealing`
- 양자영감 baseline: `QUBO`를 직접 다루는 one-hot simulated annealing
- agentic recovery layer: `QC Agent`, `Reframing Agent`, `Recovery Planner Agent`, `Validation Agent`, `Harness Agent`

## 본선 확장 계획

- 더 정교한 공정 단계 모델링: 조립, 검사, 포장, 재검사 분리
- rule-based agent를 실제 tool-calling agent로 확장
- Sponsor Platform용 adapter 추가: 현재는 문서와 placeholder만 제공
- OR-Tools 또는 MILP baseline 추가
- 대회 발표용 실시간 이벤트 주입 및 자동 복구 데모

## 제출 관련 문서

- 최종 제안서 초안: [proposal/05_final_proposal_draft.md](proposal/05_final_proposal_draft.md)
- 발표 아웃라인: [docs/final_presentation_outline.md](docs/final_presentation_outline.md)
- 심사 전략: [docs/judging_strategy.md](docs/judging_strategy.md)
- 제출 체크리스트: [docs/submission_checklist.md](docs/submission_checklist.md)

## AI 도구 활용

AI 도구 사용 범위와 책임 분리는 [docs/ai_usage_disclosure.md](docs/ai_usage_disclosure.md)에 정리했습니다.

## License

This repository is released under the [MIT License](LICENSE).
