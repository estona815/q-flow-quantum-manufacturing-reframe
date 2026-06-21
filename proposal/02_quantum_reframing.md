# 02. Quantum Reframing

## 원래 문제에서 수학적 문제로

원래 문제는 "어떤 작업을 어느 설비에 언제 배치할 것인가"에 관한 제조 스케줄링 문제다. 이를 시간 인덱스 기반 조합최적화 문제로 바꾸면 다음과 같이 표현할 수 있다.

- 작업 집합 `I`
- 설비 집합 `M`
- 시간 슬롯 집합 `T`
- 이진 변수 `x_(i,m,t)`

`x_(i,m,t) = 1`이면 작업 `i`가 설비 `m`에서 시간 슬롯 `t`에 시작되는 것을 의미한다.

## QUBO / Ising 관점의 표현

프로토타입은 아래 목적과 제약을 패널티 항으로 합쳐 QUBO를 만든다.

### 목적 항

1. 완료 시점이 늦을수록 큰 비용
2. release/predecessor 이후 대기 시간이 길수록 큰 비용
3. 검사 필요 작업의 납기 초과 비용
4. 제품군 전환에 따른 setup cost

### 제약 패널티 항

1. 각 작업은 정확히 한 번만 배정
2. 같은 설비의 같은 시간대 중복 배정 금지
3. 선행 작업이 끝나기 전 후행 작업 시작 금지

QUBO는 일반적으로

`min x^T Q x`

형태로 쓰이며, 필요하면 Ising Hamiltonian으로도 바꿀 수 있다. 본 프로젝트는 구현 난이도와 설명 용이성을 위해 우선 QUBO dictionary를 중심으로 다룬다.

## 기대효과

- 작은 문제에서는 고전 방식과 동일한 데이터로 직접 비교 검증 가능
- 중간 규모부터는 penalty tuning과 탐색기 구조 차이가 성능 차이로 드러남
- Sponsor Platform의 gate-based, neutral atom, photonic 환경으로 표현식을 확장할 수 있음

## 한계 인식

현재 NISQ 환경에서는 다음 제한이 분명하다.

- 큐비트 수 또는 모드 수 제한
- 노이즈와 샷 수 제한
- 임베딩 오버헤드
- time-indexed QUBO의 변수 수 증가
- penalty scaling 민감도

따라서 본 프로젝트는 "양자 우월성 주장"보다 "양자 친화적 문제 재정의와 실험 프로토콜 정립"에 초점을 둔다.

## Sponsor Platform 확장 방향

### IonQ

QUBO를 cost Hamiltonian으로 바꾸고, 얕은 깊이의 QAOA 또는 variational hybrid workflow로 확장하는 경로가 자연스럽다. 현재는 실제 API 호출 대신, cost term 생성과 파라미터 최적화 루프를 adapter placeholder로 남긴다.

### Pasqal

neutral atom 기반 QUBO/Ising 표현과 analog 또는 digital-analog workflow를 연결하기 좋다. 작업-설비-시간 변수의 binary structure를 유지한 채 penalty-weighted objective를 매핑하는 실험이 가능하다.

### Quandela

photonic variational approach 또는 QUBO 예제 기반 워크플로로 확장 가능하다. 현재 단계에서는 Perceval의 QUBO 관련 예제를 참고해, 스케줄링 QUBO를 photonic-friendly cost evaluation으로 옮기는 설계 문서만 제공한다.
