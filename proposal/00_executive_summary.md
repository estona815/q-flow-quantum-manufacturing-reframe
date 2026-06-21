# Executive Summary

## 프로젝트 개요

본 프로젝트는 다중 공정 제조라인에서 발생하는 병목, 대기, 설비 유휴, 검사 지연, 재검사 리스크를 하나의 스케줄링 문제로 통합하고, 이를 양자컴퓨팅 관점에서 `QUBO(Quadratic Unconstrained Binary Optimization)`로 재정의한다. 여기에 더해 품질 이벤트가 발생했을 때 `QC Agent -> Reframing Agent -> Recovery Planner Agent -> Validation Agent -> Harness Agent`가 자동으로 복구 루프를 수행하는 self-healing manufacturing 구조를 제안한다.

## 왜 중요한가

제조라인 스케줄링은 설비 수, 작업 수, 검사 공정, 선후관계, 제품군 전환이 늘어날수록 탐색 공간이 급격히 증가한다. 실제 현장에서는 규칙 기반 dispatching, 휴리스틱, MILP, OR-Tools, simulated annealing 등이 쓰이지만, 제약이 많아질수록 해 탐색이 어려워지고 이벤트 발생 후 복구 의사결정 속도도 떨어진다.

## 우리의 Quantum Reframing

- 원래 문제: 작업-설비-시간 배정과 선후관계, 검사 지연, setup cost가 결합된 제조 스케줄링
- 확장 문제: 검사 이상, 재검사 급증, 설비 이벤트가 생겼을 때 품질을 유지하며 자동 복구
- 양자 표현: `x_(i,m,t) = 1`이면 작업 `i`가 설비 `m`에서 시간 슬롯 `t`에 시작됨
- 목적함수: makespan, waiting time, inspection lateness, setup cost 최소화
- 제약 패널티: 단일 작업 단일 배정, 동일 설비 중복 배정 금지, 선후관계 위반 금지

## 구현 상태

현재 리포지토리는 다음을 포함한다.

- 실행 가능한 synthetic data generator
- 고전 baseline 3종: `Greedy`, `Random Search`, `Classical Simulated Annealing`
- QUBO builder와 one-hot simulated annealing 기반 양자영감 solver
- self-healing multi-agent recovery harness
- 평가기, CSV 리포트, SVG Gantt 시각화
- 예선용 기획서 초안, 발표 자료 아웃라인, 심사 전략 문서

## 현재 검증 결과

기본 시드 기준으로 small, medium, large 세 문제 크기에서 end-to-end 실행을 확인했다. 최고 성능은 현재 `random_search`가 기록했지만, QUBO 기반 solver도 같은 문제 정의를 공유하며 유효한 해를 안정적으로 산출했다. 추가로 설비 outage, inspection spike, combined rework wave 시나리오에서 agent harness가 fallback 검증과 policy patch를 포함한 자동 복구를 수행한다.

## 본선 방향

1. 현 프로토타입의 QUBO penalty를 더 정교화한다.
2. rule-based agent를 실제 tool-calling agent로 확장한다.
3. IonQ, Pasqal, Quandela용 adapter placeholder를 실제 SDK 호출 레벨로 확장한다.
4. 고전 MILP/OR-Tools baseline을 추가해 비교를 강화한다.
5. 대회 발표용 실시간 품질 이벤트 주입 데모를 준비한다.
