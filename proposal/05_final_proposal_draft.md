# 품질 이벤트 대응형 Self-Healing Manufacturing: AI Agent + Quantum Reframing 기반 QUBO 작업 배치·설비 복원 최적화

## 1. 문제 배경 및 산업적 중요성

제조 현장에서는 여러 생산 lot이 병렬 설비, 검사 장비, 컨베이어 구간, 포장 셀을 공유한다. 작업 배치와 설비 할당이 비효율적이면 병목 설비에서 대기열이 길어지고, 비전 검사 지연과 재검사 큐가 누적되며, 납기 불안정과 설비 유휴가 동시에 발생한다. 더 큰 문제는 이런 상태에서 설비 이상이나 품질 이벤트가 발생하면, 운영자가 짧은 시간 안에 다시 의사결정을 내려야 한다는 점이다.

본 프로젝트는 이 문제를 "여러 설비와 시간 슬롯에 대한 이산 배정"이라는 관점에서 재정의하는 데서 한 걸음 더 나아간다. 핵심은 단순한 작업 순서 정렬이 아니라, 선후관계, 검사 지연, 제품군 전환 비용, 재검사 리스크를 함께 고려하는 조합최적화 문제를 만들고, 이벤트 발생 시 자동 복구까지 포함하는 운영 루프를 설계하는 것이다.

## 2. 기존 접근 방식의 한계

현장에서는 규칙 기반 dispatching, 휴리스틱, local search, simulated annealing, MILP, constraint programming 등이 널리 사용된다. 그러나 다음 조건이 동시에 등장하면 해 탐색이 빠르게 어려워진다.

- 작업 수 증가
- 설비별 처리시간 차이
- 검사 및 재검사 대기 반영
- 제품군 전환에 따른 setup cost 반영
- 선후관계가 있는 다공정 흐름
- 이벤트 발생 후 빠른 재스케줄링 요구

즉, 고전 기법은 여전히 중요하지만, 제약 구조를 다른 계산 패러다임으로 옮겨보는 연구 가치가 충분하고, 복구 루프까지 자동화하는 계층이 추가로 필요하다.

## 3. Quantum Reframing

본 프로젝트는 제조라인 작업 배치 문제를 다음과 같이 재정의한다.

- 원래 문제: 다중 공정 제조라인의 작업 배치 및 설비 스케줄링
- 확장 문제: 검사 이상, 재검사 급증, 설비 이벤트가 발생했을 때 품질을 유지하며 자동 복구
- 수학적 문제: 제약조건이 있는 조합최적화 문제
- 양자 표현: 이진 변수 기반 QUBO / Ising Model
- 기대효과: 작은 규모 직접 검증, 중간 규모에서 양자/양자영감 최적화 가능성 탐색
- 한계: NISQ 장비의 큐비트 수, 노이즈, 임베딩 오버헤드, 변수 수 증가

본 제안의 목적은 양자 우월성을 단정하는 것이 아니라, 산업 문제를 양자 친화적 형태로 바꾸고 실제 검증 파이프라인과 자동 복구 루프까지 연결하는 데 있다.

## 4. 수학적 정의 및 QUBO formulation

작업 `i`, 설비 `m`, 시간 슬롯 `t`에 대해 이진 변수 `x_(i,m,t)`를 정의한다.

- `x_(i,m,t) = 1`이면 작업 `i`가 설비 `m`에서 슬롯 `t`에 시작
- `x_(i,m,t) = 0`이면 해당 배정이 선택되지 않음

목적함수에는 다음 비용을 포함한다.

1. 총 완료시간 makespan 최소화
2. 선행 작업 종료 후 후행 작업이 시작되기까지의 waiting 최소화
3. 검사 필요 작업의 지연 최소화
4. 제품군 전환에 따른 setup cost 최소화
5. 복구 시나리오에서 남은 작업의 time-to-recovery 최소화

제약 패널티는 다음과 같다.

1. 각 작업은 정확히 한 번 배정
2. 동일 설비·동일 시간대 중복 배정 금지
3. 선후관계 위반 금지

구현에서는 이 항들을 합쳐 `x^T Q x` 형태의 QUBO dictionary를 만든다. time-indexed formulation은 설명이 직관적이고 구현이 단순하다는 장점이 있으나, 변수 수가 빠르게 증가한다는 단점도 함께 가진다. 복구 단계에서는 이미 끝난 작업을 제외하고 남은 작업만 다시 문제화해 새로운 QUBO 인스턴스를 만든다.

## 5. 양자 기술 접근 전략

현재 프로토타입은 Python에서 QUBO를 직접 최소화하는 one-hot simulated annealing을 사용한다. 이는 실제 양자 하드웨어가 아니지만, 양자 친화적 문제 표현과 solver interface를 검증하기 위한 중간 단계로 적절하다. 동시에 agent layer는 품질 이벤트를 읽고, 상황별 정책을 선택하며, 고전 solver와 QUBO solver를 모두 호출한 뒤 복구안을 자동 검증한다.

본선 확장 전략은 다음과 같다.

- IonQ: QUBO를 cost Hamiltonian으로 바꾼 뒤 shallow-depth QAOA 또는 variational hybrid workflow 검토
- Pasqal: neutral atom 기반 QUBO/Ising mapping과 digital-analog optimization workflow 검토
- Quandela: photonic variational/QUBO 예제를 바탕으로 cost evaluation 실험 경로 설계

현재 단계에서는 정확성이 불명확한 API 코드를 피하기 위해 adapter placeholder와 문서만 제공한다.

## 6. 구현 계획

리포지토리는 문서, 코드, 노트북, 결과 산출물을 분리해 구성한다.

- `src/data_generator.py`: synthetic 제조 데이터 생성
- `src/classical_baselines.py`: Greedy, Random Search, Classical SA
- `src/qubo_builder.py`: 작업-설비-시간 배정의 QUBO 구성
- `src/quantum_solver_sim.py`: QUBO 기반 양자영감 solver
- `src/self_healing_agents.py`: QC, 복구 계획, 검증, 하네스 orchestration
- `src/evaluator.py`: 공통 지표 계산
- `src/visualize.py`: SVG Gantt chart 생성
- `src/main.py`: 전체 파이프라인 실행

## 7. 고전 컴퓨팅 대비 비교 검증 방법

비교는 small, medium, large 세 문제 크기에서 수행한다.

| 규모 | 작업 수 | 설비 수 | 시간 슬롯 수 |
| --- | --- | --- | --- |
| Small | 4 | 2 | 4 |
| Medium | 8 | 3 | 6 |
| Large | 12 | 4 | 8 |

비교 항목은 다음과 같다.

- objective score
- constraint violation count
- makespan
- waiting time
- runtime
- scalability
- solution quality
- interpretability
- hardware readiness
- time-to-recovery
- schedule stability
- recovery gain
- quality guard pass rate

기본 시드 1회 실행에서는 `random_search`가 small 26.0, medium 92.0, large 79.5로 가장 좋았고, `qubo_annealing`은 각각 27.5, 100.5, 87.0을 기록했다. 추가로 self-healing harness는 `machine_outage`, `inspection_spike`, `combined_rework_wave` 시나리오를 자동 생성하고, policy patch를 통해 fallback 검증까지 수행한다. 이 결과는 QUBO 기반 접근이 이미 실행 가능함을 보여주지만, penalty tuning과 solver 개선이 추가로 필요함도 함께 보여준다.

## 8. 본선 시연 계획

본선에서는 다음 흐름으로 시연한다.

1. medium instance를 실시간 생성
2. 설비 outage 또는 inspection spike를 주입
3. QC Agent가 품질 우선 또는 균형 정책을 선택
4. Recovery Planner Agent가 고전 solver와 QUBO solver를 모두 호출
5. Validation Agent가 recovery gain과 quality guard를 계산
6. Sponsor Platform 확장 구조를 adapter diagram으로 제시

이렇게 하면 문제 정의와 구현의 일관성을 짧은 시간 안에 보여줄 수 있다.

## 9. 산업 적용 가능성 및 확장성

이 접근은 반도체 후공정, SMT 조립 셀, 배터리 모듈 검사, 자동포장 라인, 물류 허브의 sorter scheduling 등으로 확장 가능하다. 특히 다음 조건을 가진 산업에 적합하다.

- 병렬 설비 선택이 중요함
- 검사 또는 품질 게이트가 병목을 유발함
- 제품군 전환 비용이 존재함
- 일정 변경이 잦고 운영 의사결정이 복잡함
- 이벤트 발생 후 빠른 자율 복구가 중요함

## 10. 한계와 리스크 관리

현재 한계는 명확하다.

- time-indexed QUBO의 변수 수 증가
- setup cost의 근사 표현
- one-hot annealing이 실제 양자 하드웨어가 아님
- 합성 데이터가 실제 MES/APS 데이터보다 단순함
- 현재 agent는 rule-based orchestration이며 live MES 연결이 아님

대응 방안은 다음과 같다.

- small/medium 문제에서 먼저 엄밀 검증
- penalty tuning 실험 로그 축적
- 실제 현장 데이터 구조를 흉내 낸 synthetic schema 개선
- 본선 전 classical MILP/OR-Tools baseline 추가
- 본선 전 tool-calling 또는 Agents SDK 구조로 agent layer 확장 검토

## 11. AI 도구 활용 범위

AI 도구는 다음 범위에서 보조적으로 활용한다.

- 문제 구조화 보조
- 문서 초안 작성 보조
- 코드 템플릿 생성 보조
- 복구 루프와 실험 구조 설계 보조

최종 문제 정의, 검증, 수치 해석, 제출 책임은 참가팀에 있다.

## 12. 참고문헌

검증된 참고문헌 후보와 Sponsor Platform 관련 공식 자료는 [proposal/references.md](/Users/hantaeheuk/Documents/공모전용/quantum-manufacturing-reframe/proposal/references.md)에 정리한다.
