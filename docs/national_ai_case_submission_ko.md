# 전국민 AI 활용 사례 공모전 제출 본문 초안

## 사례 제목

Codex 기반 AI 프로젝트 자동화 활용 사례

## 한 줄 요약

Codex와 생성형 AI를 활용해 프로젝트 기획, 코드 실행, 비교 실험, 문서화, 제출 패킷 정리까지 하나의 흐름으로 연결한 실제 학습·개발 사례다.

## 활용 배경

학생 개인이 짧은 기간 안에 아이디어를 구체화하고, 실행 가능한 프로토타입을 만들고, 결과를 비교 검증하고, 최종 제출 문서까지 정리하는 일은 생각보다 많은 시간이 든다. 이번 사례에서는 이 과정을 분절된 작업이 아니라 하나의 AI 협업 워크플로로 묶는 데 초점을 맞췄다.

## 실제 활용 방식

1. 프로젝트 문제 정의를 정리하고, 제조 스케줄링 문제를 어떤 구조로 실험할지 설계했다.
2. Codex 기반 지원으로 Python 프로토타입 구조를 빠르게 정리하고, 재실행 가능한 코드 흐름을 다듬었다.
3. 고전 baseline과 양자영감 QUBO 접근을 같은 데이터에서 비교하도록 실험 파이프라인을 구성했다.
4. 실행 결과를 CSV, Markdown 리포트, SVG 시각화로 자동 정리해 바로 검토 가능한 형태로 만들었다.
5. README, 제안서, 심사 대응 메모, 발표 아웃라인, AI 사용 공개문서까지 이어서 정리했다.
6. 마지막으로 현재 지원 가능한 대회별 제출 패킷까지 생성해, 실제 지원 직전 복붙 가능한 답안 구조로 만들었다.

## 결과

- 실행 가능한 로컬 Python 프로토타입 확보
- benchmark 비교 결과와 보고서 자동 생성
- self-healing manufacturing이라는 차별화된 설명 구조 정리
- 제출용 문서, 체크리스트, 심사 대응 자료까지 한 번에 정리

## 구체적인 성과 예시

- `python3 src/main.py` 실행만으로 주요 산출물을 다시 생성할 수 있다.
- `outputs/comparison_report.md`에서 baseline과 quantum-inspired 결과를 비교할 수 있다.
- `outputs/agent_harness_report.md`에서 품질 이벤트 발생 시 agent 복구 흐름을 확인할 수 있다.
- `docs/ai_usage_disclosure.md`로 AI 도구 사용 범위와 책임을 명확히 공개했다.

## 이전 방식과 달라진 점

- 예전에는 아이디어 메모, 코드, 보고서, 발표자료가 따로 놀기 쉬웠다.
- 이번에는 AI를 활용해 요구사항 정리부터 검증, 문서화, 제출 준비까지 연결하면서 속도와 정리 품질이 동시에 좋아졌다.
- 특히 혼자 진행하는 학생 프로젝트에서 "어디서부터 손대야 할지 모르는 상태"를 빠르게 벗어나는 데 도움이 됐다.

## 느낀 점

AI는 결과를 대신 내는 도구라기보다, 사람이 해야 할 판단을 더 빠르게 구조화하고 반복 작업을 줄여 주는 협업 도구로 쓸 때 가장 효과적이었다. 최종 문제 정의, 수치 해석, 검증, 제출 책임은 사람에게 남겨 두는 방식이 실제 프로젝트 운영에 더 적합했다.

## 첨부하면 좋은 증빙

- [README.md](../README.md)
- [outputs/comparison_report.md](../outputs/comparison_report.md)
- [outputs/agent_harness_report.md](../outputs/agent_harness_report.md)
- [docs/agent_architecture.md](agent_architecture.md)
- [docs/ai_usage_disclosure.md](ai_usage_disclosure.md)
