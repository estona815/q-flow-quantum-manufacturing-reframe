# Submission Checklist

## 제출물

- `proposal/05_final_proposal_draft.md`
- `proposal/references.md`
- `README.md`
- `docs/final_presentation_outline.md`
- `docs/judging_strategy.md`
- `docs/agent_architecture.md`
- `docs/ai_usage_disclosure.md`
- `outputs/comparison_report.md`
- `outputs/agent_harness_report.md`
- `outputs/submission_summary.md`

## 데모 체크

- `python3 src/main.py`가 에러 없이 종료되는지
- `outputs/baseline_results.csv`, `outputs/quantum_results.csv`, `outputs/agent_recovery_results.csv`가 최신인지
- `figures/*.svg`가 생성되었는지
- notebook이 JSON 손상 없이 열리는지

## 발표 메시지

- 우리는 단순 스케줄러가 아니라 self-healing manufacturing prototype을 만들었다
- AI agent가 QC, 재문제화, 복구, 검증, harness patch를 자동 수행한다
- Quantum Reframing은 복잡한 복구 문제를 QUBO로 표현하는 데 쓰였다
- 고전 baseline과 양자영감 solver를 모두 비교해 정직하게 검증했다

## 남은 고도화 여지

- OR-Tools / MILP baseline 추가
- 실제 MES 로그 구조 반영
- Sponsor Platform adapter 구체화
- rule-based agent를 tool-calling agent로 확장
