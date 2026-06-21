# 04. Validation Plan

## 검증 원칙

검증은 반드시 "같은 문제 정의, 같은 데이터, 같은 지표" 위에서 진행한다. 양자영감 방식이 고전 baseline보다 항상 낫다는 결론을 전제하지 않는다. 복구 시나리오에서도 fallback보다 나은지, quality guard를 지키는지, 복구 시간이 줄어드는지를 별도로 본다.

## 벤치마크 크기

| 규모 | 작업 수 | 설비 수 | 시간 슬롯 수 | 목적 |
| --- | --- | --- | --- | --- |
| Small | 4 | 2 | 4 | 수식/코드/시각화가 모두 맞는지 손검증 가능 |
| Medium | 8 | 3 | 6 | 예선 발표용 대표 사례 |
| Large | 12 | 4 | 8 | 변수 수 증가와 확장 한계 설명 |

## 비교 지표

- objective score
- constraint violation count
- makespan
- waiting time
- machine idle time
- inspection lateness
- runtime
- scalability
- interpretability
- hardware readiness
- time-to-recovery
- schedule stability
- recovery gain
- quality guard pass rate

## 현재 기본 실행 결과

기본 시드 1회 실행 기준:

- Small: `random_search`와 `classical_sa`가 `26.0`, `qubo_annealing`은 `27.5`
- Medium: `random_search`와 `classical_sa`가 `92.0`, `qubo_annealing`은 `100.5`
- Large: `random_search`와 `classical_sa`가 `79.5`, `qubo_annealing`은 `87.0`

복구 하네스는 small/medium/large에서 `machine_outage`, `inspection_spike`, `combined_rework_wave`를 자동 생성한다. 현재 실행에서는 medium/large의 여러 시나리오에서 `qubo_recovery`가 선택되었고, 일부 small 또는 outage 상황에서는 classical reactive solver가 더 적합했다.

## QUBO 성장 분석

현재 구현에서 관찰된 변수 수와 항 수는 다음과 같다.

| 규모 | QUBO 변수 수 | QUBO 항 수 |
| --- | --- | --- |
| Small | 23 | 175 |
| Medium | 83 | 1661 |
| Large | 184 | 5475 |

즉, time-indexed 변수화는 설명력이 좋지만 문제 크기가 커질수록 급격한 성장을 보인다. 이 점은 본선 발표에서 한계로 분명히 설명해야 한다.

## 데모 시연 계획

### 예선 제출 단계

- 문제 정의와 QUBO formulation 설명
- small/medium/large 비교표 제시
- agent harness 결과표 제시
- Gantt SVG를 통해 스케줄 차이 시각화

### 본선 시연 단계

- medium instance를 실시간으로 재실행
- machine outage 또는 inspection spike를 주입
- agent가 policy를 선택하고 복구 solver를 고르는 과정 설명
- Sponsor Platform 확장 경로를 adapter diagram으로 설명
