---
object_type: SupplyConvoy
category: 지원
---

# SupplyConvoy (보급 수송대)

[[Objects/EvacUnit\|EvacUnit]]이 부상자 후송(전선→후방)을 전담한다면, 이 객체는 반대 방향(후방→전선) 수송 — 물자와 충원 인력을 같은 출동에 함께 실어 나름. 두 객체는 물리적으로 같은 자산을 공유할 수도 있지만, 역할과 트리거가 다르므로 독립 객체로 분리.

## 속성

- convoy_id
- cargo: 적재된 Resource 목록 + 적재된 Personnel 목록 (충원 대상, 결원 자체가 아니라 "출발하는 인원")
- route: 경유 Front 목록 (전투중 상태인 Front는 자동 회피)
- 출발시각, 예상도착시각(ETA)
- status: 대기 / 출동중 / 도착완료

## 동선 최적화 로직

경로 계산 시 [[Objects/Front\|Front]]의 현재 상태(전투중/소강상태/점거)를 참조해, 전투중인 구역은 우회. ETA는 거리뿐 아니라 경유 Front의 위험도까지 반영해 산출. 24시간 MVP에서는 정교한 최단경로 알고리즘보다, "전투중 Front는 후보 경로에서 제외 후 남은 경로 중 최단" 정도의 단순 규칙으로 충분.

## 출동 트리거

[[Objects/ReplenishmentBoard\|ReplenishmentBoard]]의 우선순위 랭킹 상위 항목이 출동을 트리거. 적재되는 Personnel은 [[Objects/Personnel\|Personnel]]의 전선 내부 캐스케이드 또는 [[Objects/Unit\|Unit]]의 후방 예비대 투입 판단에서 이미 매칭이 끝난 인원.

## 관계

- transports → [[Resource]] (다수)
- transports → [[Personnel]] (다수, 충원 대상)
- delivers_to → [[Unit]]
- dispatched_by ← [[ReplenishmentBoard]]
- avoids → [[Front]] (상태=전투중인 구간)

## 비고

본인이 처음 제미나이와 구상했던 "후송 마치고 복귀하는 차량에 보급을 싣는" 왕복 동선 아이디어의 발전형. 지금은 EvacUnit과 SupplyConvoy를 별도 객체로 분리했지만, 물리적으로 같은 차량/헬기 자산이 양쪽 역할을 겸할 수 있다는 확장 개념은 피칭에서 "왕복 효율화"로 여전히 강조 가능.
