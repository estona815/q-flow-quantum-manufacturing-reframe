# Submission Summary

## 핵심 포지셔닝

이 프로젝트는 제조라인 스케줄링을 QUBO로 재정의하는 데서 멈추지 않고, 품질 이벤트가 발생했을 때 여러 agent가 자동으로 QC, 재문제화, 복구, 검증, 하네스 patch를 수행하는 self-healing manufacturing prototype으로 확장했다.

## 대표 수치

- Best classical benchmark: `random_search` on `small` with objective `26.0`
- Best quantum-inspired benchmark: `qubo_annealing` on `small` with objective `27.5`
- Best agent recovery: `qubo_recovery` on `large / inspection_spike` with recovery gain `223.0`

## 제출 직전 체크 포인트

- 예선 문서: `proposal/05_final_proposal_draft.md`
- 발표 아웃라인: `docs/final_presentation_outline.md`
- 심사 전략: `docs/judging_strategy.md`
- 에이전트 구조 설명: `docs/agent_architecture.md`
- 비교 결과: `outputs/comparison_report.md`, `outputs/agent_harness_report.md`
- 검증 명령: `python3 -m compileall src`, `python3 src/main.py`, `python3 -m json.tool notebooks/demo_pipeline.ipynb >/dev/null`