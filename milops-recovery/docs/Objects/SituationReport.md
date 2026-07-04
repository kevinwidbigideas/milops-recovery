---
object_type: SituationReport
category: 트리거
---

# SituationReport (전황 보고)

전체 시스템의 쓰기(write) 트리거. 모든 Unit/Battle/Personnel/Resource/Casualty 상태 갱신은 이 객체로부터 시작됨. 다음 단계(LLM 파싱)에서 다룰 "비정형 보고 → 구조화 데이터" 변환의 입력이 바로 이 객체.

## 속성

- report_id
- unit_id (보고 주체)
- timestamp
- report_type: 정기 / 긴급 / 전투완료
- raw_text (원문 비정형 보고 — 무전, 텍스트 등)
- parsed_data (LLM이 구조화한 결과 — Unit/Personnel/Resource/Casualty/Battle 갱신값)

## 갱신 주기 규칙

- **정기(기본)**: 1시간 단위로 보고 Unit이 자동 갱신
- **긴급(즉시 push)**: 전황이 급박하게 돌아가면 1시간을 기다리지 않고 연락망에서 즉시 push — 예: 대규모 피해 발생, 적 기습
- **전투완료(즉시 push)**: Battle이 종료되는 순간 즉시 push — Battle의 최종 피해 집계와 Front 상태 갱신을 지연 없이 반영

## 관계

- submitted_by → [[Unit]]
- triggers → [[Battle]] (신규 생성 또는 갱신)
- triggers → [[Personnel]], [[Resource]], [[Casualty]] (상태 갱신)

## 비고

이 객체가 정의되면서 "실시간"이 정확히 무슨 의미인지 명확해짐 — 완전한 스트리밍이 아니라, 1시간 틱 기본 + 긴급 상황에서의 즉시 push라는 현실적인 하이브리드 모델. 다음 단계 LLM 파싱 설계 시, raw_text를 받아 parsed_data로 변환하는 프롬프트가 이 객체의 report_type에 따라 다르게 작동해야 함 (정기 보고는 종합적 파싱, 긴급/전투완료는 핵심 수치 위주로 빠르게 파싱).
