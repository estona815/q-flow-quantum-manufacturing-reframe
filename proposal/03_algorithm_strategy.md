# 03. Algorithm Strategy

## 전체 파이프라인

프로토타입 파이프라인은 다음 단계로 구성된다.

1. synthetic 제조 데이터 생성
2. 고전 baseline 실행
3. QUBO 생성
4. 양자영감 solver 실행
5. 동일 지표로 결과 평가
6. 품질 이벤트 시나리오 생성
7. multi-agent 복구 루프 실행
8. CSV/Markdown/SVG 산출물 생성

## 데이터 생성 전략

`data_generator.py`는 아래 요소를 포함한 synthetic instance를 만든다.

- 작업 수, 설비 수, 시간 슬롯 수
- 설비별 처리시간
- 선후관계
- release slot
- inspection required 여부
- rework risk 계수
- due slot
- product family

이 데이터는 제조 현실감을 유지하되, 예선과 본선 초기 데모에서 재현 가능한 작은 규모로 제한한다.

## 고전 baseline

### Greedy

납기, 검사 여부, release를 반영한 우선순위로 작업을 정렬한 뒤, 가장 이른 feasible slot에 배정한다.

### Random Search

우선순위와 설비 편향을 여러 번 무작위 샘플링한 뒤, constructive decoder가 가장 좋은 해를 고르는 방식이다.

### Classical Simulated Annealing

우선순위 score와 설비 편향을 조금씩 흔들며 해를 개선한다. 완전 탐색이 아니라 decoder 기반 개선이라 계산량을 통제하기 쉽다.

## QUBO builder

`qubo_builder.py`는 각 feasible `(job, machine, start)` 조합을 이진 변수 하나로 만들고, 다음 항을 조립한다.

- assignment one-hot penalty
- machine overlap penalty
- precedence penalty
- completion cost
- waiting cost approximation
- inspection lateness cost
- setup cost approximation

현재 setup cost는 연속 작업 간 전환비용을 정확히 표현하기보다, 같은 설비에서 서로 다른 제품군 조합이 동시에 선택될 때의 비용을 근사하는 수준이다.

## Quantum-inspired solver

`quantum_solver_sim.py`는 one-hot feasible subspace를 유지하는 simulated annealing을 사용한다. 각 작업은 자신의 feasible option 중 정확히 하나만 선택하며, energy는 QUBO로 계산한다.

- QUBO 자체를 직접 최소화한다.
- 제약 위반이 energy 증가로 반영된다.
- Sponsor Platform adapter가 생기면 동일 QUBO 구조를 재사용할 수 있다.

## Multi-Agent Recovery Layer

`self_healing_agents.py`는 다음 agent를 로컬에서 재현 가능한 형태로 구현한다.

- `QC Agent`: 병목 설비와 고위험 작업을 찾아 정책을 선택
- `Harness Agent`: machine outage, inspection spike, combined rework wave 시나리오 생성
- `Reframing Agent`: 완료 작업을 제외하고 남은 작업만 새 QUBO 인스턴스로 재구성
- `Recovery Planner Agent`: 고전 solver와 QUBO solver를 모두 호출한 뒤 정책 점수로 복구안 선택
- `Validation Agent`: recovery gain, time-to-recovery, quality guard, schedule stability 계산

이 구조 덕분에 프로젝트는 정적 스케줄링 실험이 아니라 `sense -> reframe -> recover -> validate -> learn` 루프로 설명될 수 있다.

## Sponsor Platform adapter 전략

현재 저장소는 정확하지 않은 API 호출을 피하기 위해 placeholder만 둔다.

- `IonQAdapter`: QAOA/variational hybrid workflow로 넘길 cost Hamiltonian 생성
- `PasqalAdapter`: QUBO/Ising coefficient를 neutral atom workflow에 맞게 변환
- `QuandelaAdapter`: photonic variational/QUBO 예제에 맞는 cost-evaluation wrapper 제공

본선에서는 실제 SDK와 샘플 노트북을 확인한 뒤 adapter를 채운다.
