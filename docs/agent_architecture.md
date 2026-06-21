# Agent Architecture

## 핵심 메시지

이 프로젝트의 차별점은 "스케줄러 1개"가 아니라, 품질 이벤트가 발생했을 때 여러 agent가 자동으로 판단과 복구를 이어붙이는 `self-healing manufacturing loop`에 있다.

```mermaid
flowchart LR
    A["Production State"] --> B["QC Agent"]
    B --> C["Incident Router / Policy Agent"]
    C --> D["Quantum Reframing Agent"]
    D --> E["Recovery Planner Agent"]
    E --> F["Validation Agent"]
    F --> G["Harness Agent"]
    G --> H["Updated Scenario Library"]
    H --> B
```

## Agent 역할

### QC Agent

- 검사 필요 작업, 재검사 리스크, 병목 설비를 읽는다.
- 현재 이벤트가 `품질 우선`, `균형`, `처리량 우선` 중 어떤 정책을 따라야 하는지 결정한다.

### Incident Router / Policy Agent

- 설비 outage, inspection spike, combined rework wave를 분류한다.
- 상황에 맞는 복구 정책과 우선순위를 넘긴다.

### Quantum Reframing Agent

- 현재 라인 상태를 새 `job-machine-time` QUBO 인스턴스로 바꾼다.
- 완료된 작업은 제거하고, 진행 중 작업과 영향 받은 작업만 다시 문제화한다.

### Recovery Planner Agent

- Greedy, Random Search, Classical SA, QUBO recovery solver를 모두 호출할 수 있다.
- 정책별 점수 함수로 후보를 비교하고 최종 복구안을 선택한다.

### Validation Agent

- quality guard, recovery gain, schedule stability, time-to-recovery를 계산한다.
- 성능이 부족하면 fallback보다 나은지 확인하고 patch 필요 여부를 표시한다.

### Harness Agent

- 실패한 정책은 `quality_first` patch로 자동 재실행한다.
- 시나리오 결과를 CSV와 Markdown으로 남기고, 제출 직전까지 회귀 테스트처럼 반복 확인할 수 있게 한다.

## OpenAI Agents SDK 확장 경로

현재 코드는 외부 API 없이 로컬에서 재현 가능하도록 rule-based orchestration을 사용한다. 제출 이후에는 [OpenAI Agents SDK 가이드](https://developers.openai.com/api/docs/guides/agents)와 [Sandbox Agents 가이드](https://developers.openai.com/api/docs/guides/agents/sandboxes)를 따라 다음과 같이 확장할 수 있다.

- QC Agent를 tool-calling agent로 바꿔 MES/검사 로그를 직접 읽기
- Recovery Planner Agent를 multi-agent handoff 구조로 분리
- Harness Agent를 eval harness와 연결해 자동 회귀 테스트
- Sandbox Agent로 시뮬레이션 입력/출력 파일을 분리 관리
