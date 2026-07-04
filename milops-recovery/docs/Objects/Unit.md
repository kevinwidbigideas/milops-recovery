---
object_type: Unit
category: 부대
---

# Unit (부대: 대대/중대/소대/분대)

## 속성

- unit_id
- echelon: 대대 / 중대 / 소대 / 분대
- 의사결정권자
- combat_effectiveness (파생값, Personnel·Resource로부터 계산)
- combat_sustainable_days (파생값, 아래 "전투지속가능일 계산 로직" 참고)
- status: Active / Critical / Withdrawn (파생값, 중앙 결심지원 엔진 출력)

## 전투지속가능일 계산 로직

Personnel(인원/전투력)과 Resource(물자) 두 축을 모두 종합해야 나오는 값. 한쪽만 보면 잘못된 판단으로 이어짐 — 물자가 충분해도 전투력이 부족하면 전선을 못 버티고, 인원이 많아도 물자가 없으면 마찬가지.

엔진은 숫자(며칠 지속 가능)만이 아니라 그 이유(reason)도 같이 출력:

- 예: 전투력 부족으로 적군 대비 낮은 우위. 지속가능일 안에 충원/물자 보충이 안 되면 그 기간 동안 전선 유지 후 퇴각 필요.
- 예: 인력은 충분하나 전투에 필요한 물자가 부족 → 보급 우선 권고.
- 예: 지속가능일 기준 전선 유지 가능 + 적의 충원 부족 확인 시 → 전선 탈환 혹은 밀어내기 가능 권고.

이 reason 텍스트가 곧 중앙 결심지원 엔진의 출력 설명이며, 피칭 데모에서 "왜 이 부대를 빼는지"를 보여주는 핵심 화면.

## 후방 예비대 투입 판단

[[Objects/Personnel\|Personnel]]의 전선 내부 매칭 캐스케이드(같은 상위 Unit → 같은 Mission 공유 부대)는 전술적 임시방편일 뿐, 전선 전체의 총 전투력을 늘리지는 못함. 후방 예비대를 투입할지는 차원이 다른 전략적 결정이며, 두 가지 경우에 트리거됨.

- 전선 내부 캐스케이드로 결원을 다 못 채운 경우
- 캐스케이드와 무관하게, combat_sustainable_days 자체가 짧고 [[Objects/Front\|Front]]의 전략적 중요도·상대적 우위가 높아서 애초에 전선 내부 자원만으로는 구조적으로 부족한 경우

판단 입력값: Front.전략적중요도, Front.상대적우위, Mission.중요도, Unit.combat_sustainable_days — 이 네 가지를 종합해 "예비대 투입" 여부를 출력. [[Objects/ReplenishmentBoard\|ReplenishmentBoard]]가 이 판단에 필요한 정보(전선별 결원·물자부족 현황)를 한눈에 보여주는 입력 자료 역할.

## 관계

- belongs_to → [[Nation]]
- parent_of → [[Unit]] (자기참조, 계층 구조 — 실제 작동은 소대-분대 2단계만, 대대-중대는 스키마상 존재만)
- has → [[Personnel]] (다수)
- has → [[Resource]] (다수)
- has → [[Casualty]] (다수)
- located_in → [[Front]]
- assigned_to → [[Mission]] (N:N 확정)
- participates_in → [[Battle]] (N:N)

## 비고

이 온톨로지의 중심 객체. 거의 모든 다른 객체가 Unit을 거쳐 연결됨. 중앙 결심지원 엔진의 입력(Personnel/Resource 상태)과 출력(status, 보급/철수 권고)이 모두 이 노드에 모임.

계층(parent_of)은 소대-분대 2단계만 실제로 재귀 집계·매칭 로직을 작동시킴 — "분대에서 결원 발생 시 같은 소대 내 다른 분대에서 같은 보직 인원 충원" 시나리오가 이 2단계로 충분히 시연 가능. 대대-중대는 스키마에만 존재해 확장 가능성을 보여주는 용도.
