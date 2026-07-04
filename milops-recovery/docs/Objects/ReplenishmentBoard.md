---
object_type: View (Derived)
category: 결심지원 산출물
---

# ReplenishmentBoard (통합 보충 우선순위 보드)

독립된 원본 데이터를 갖는 객체가 아니라, 다른 객체들의 그래프 링크를 순회해 자동으로 계산되는 파생 뷰. 온톨로지 구조를 짠 핵심 이유가 바로 이 보드를 JOIN 없이 만들 수 있다는 점.

이 보드가 보여주는 결원·물자부족은 [[Objects/Personnel\|Personnel]]의 전선 내부 매칭 캐스케이드로 이미 해소된 항목이 아니라, **캐스케이드로도 못 채운 잔여분**과 **구조적으로 전선 전체 전투력이 부족한 상황**임. 즉 이 보드는 [[Objects/Unit\|Unit]]의 "후방 예비대 투입 판단"이 참조하는 핵심 입력 자료.

## 무엇을 보여주는가

- 모든 Front/Unit을 가로질러, 전선 내부 캐스케이드로 해소되지 않은 결원(Personnel.status=결원)과 물자 부족(Resource.수량 < 임계치)을 한 화면에 랭킹으로 정렬
- 랭킹 기준: Front의 전략적 중요도 + Mission의 중요도 + Unit의 combat_sustainable_days/status
- 사람뿐 아니라 물자도 동일한 보드 안에서 같이 우선순위가 매겨짐 — "이 부대는 사람도 모자라고 탄약도 모자라다"가 한 줄로 보임

## 관계

- aggregates ← [[Personnel]] (status=결원인 항목, 캐스케이드로 미해소)
- aggregates ← [[Resource]] (수량이 임계치 미만인 항목)
- ranked_by → [[Front]] (전략적 중요도)
- ranked_by → [[Mission]] (중요도)
- ranked_by → [[Unit]] (combat_sustainable_days, status)
- visible_to → 후방 지휘부, 예비대 투입 결정권자 (자동 노출, 수동 요청 불필요)
- dispatches → [[SupplyConvoy]] (우선순위 상위 항목이 출동 트리거)

## 핵심 가치 제안 (3가지)

1. **가장 우선적으로 가야 하는 전선·부대를 한눈에 안다** — 모든 Front/Unit의 결원·물자 부족이 하나의 랭킹으로 정렬되어, 어디부터 손대야 하는지 더 이상 보고서를 일일이 종합할 필요가 없음
2. **단순 물자 수송이 아니라 인력 보충까지 같은 틀에서 효율화** — 전선 내부에서 캐스케이드로 못 채운 결원과 Resource 보급 우선순위가 같은 보드에서 같이 랭킹화되어, 후방 예비대 투입 판단의 단일 근거가 됨
3. **후방 지휘부가 수동 요청 없이 자동으로 본다** — 전선이 보고를 올리고 기다리는 게 아니라, 우선순위가 갱신되는 즉시 후방에서 확인 가능

## 비고

코드 구현 시 별도 DB 테이블이 아니라, Personnel/Resource/Front/Mission/Unit을 순회하는 쿼리 함수로 구현. networkx 기준이면 "결원 또는 임계치 미만 Resource를 가진 모든 노드를 찾고, 그 노드에서 Front/Mission까지 그래프를 타고 가서 가중치를 합산"하는 형태. 피칭 데모에서 가장 보여주기 좋은 화면 — 지휘소 대시보드의 메인 화면으로 적합.
