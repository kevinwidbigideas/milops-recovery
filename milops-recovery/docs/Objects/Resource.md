---
object_type: Resource
category: 부대 하위
---

# Resource (물자)

## 속성

- resource_id
- 종류: 식량 / 무기 / 탄약 / 기타
- 수량
- 보급 물자 우선순위 (파생값, Front·Mission 상태를 참조)
- 물자 담당자 정보

## 관계

- belongs_to → [[Unit]]
- priority_references → [[Front]] (전략적 중요도 참조)
- priority_references → [[Mission]] (중요도 참조)

## 비고

보급 우선순위가 Front/Mission을 다시 참조하는 부분이 전체 온톨로지에서 가장 중요한 순환 구조. 개요 노트의 "핵심 순환 구조" 섹션 참고.
