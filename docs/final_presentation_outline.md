# Final Presentation Outline

7분 발표 기준, 10장 내외를 권장한다.

## Slide 1. 산업 현장의 실제 문제

- 제조라인에서 병목, 검사 지연, 재검사 큐가 동시에 발생하는 장면 제시
- 핵심 메시지: 정적 스케줄링만으로는 운영 복구까지 설명하기 어렵다

## Slide 2. 왜 기존 방식이 어려운가

- 작업 수, 설비 수, 선후관계, setup cost 증가에 따른 탐색 공간 폭증
- 이벤트 발생 후 운영자가 직접 다시 판단해야 하는 부담

## Slide 3. Quantum Reframing 핵심

- `x_(i,m,t)` 정의
- 제조 스케줄링을 QUBO/Ising 관점으로 재표현

## Slide 4. Self-Healing Agent Loop

- QC Agent
- Reframing Agent
- Recovery Planner Agent
- Validation Agent
- Harness Agent

## Slide 5. QUBO 변수와 목적함수

- assignment penalty
- overlap penalty
- precedence penalty
- completion/waiting/inspection/setup cost

## Slide 6. 구현 파이프라인

- data generator
- classical baselines
- QUBO builder
- quantum-inspired solver
- agent harness

## Slide 7. 결과 및 한계

- small/medium/large benchmark 결과표
- recovery harness 결과표
- time-indexed QUBO의 성장 한계 설명

## Slide 8. Sponsor Platform 확장

- IonQ: gate-based QAOA/variational hybrid
- Pasqal: neutral atom QUBO/Ising
- Quandela: photonic variational/QUBO workflow
- Agents SDK: tool-calling recovery workflow 확장 가능성

## Slide 9. 산업 적용 가능성

- 전자부품, 포장 자동화, 검사 셀, 물류 허브로의 확장
- 운영 KPI와 연결: 납기, WIP, 검사 대기, 설비 활용률, time-to-recovery

## Slide 10. 결론

- 산업 문제 정의와 양자 재정의의 일관성
- AI agent를 붙여 단순 스케줄러에서 self-healing system으로 확장
- 본선에서 penalty tuning, adapter 구현, 고급 baseline 추가 계획
