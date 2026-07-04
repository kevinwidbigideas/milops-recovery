---
object_type: Battle
category: 전장
---

# Battle (전투)

## 속성

- battle_id
- front_id
- mission_id
- 참여 적군 부대 id (다수)
- 참여 아군 부대 id (다수)
- 아군 인명 피해
- 아군 물자 소모
- 적군 예상 피해 (현장 지휘관이 전투완료 후 push)
- 적군 예상 물자 소모 (현장 지휘관이 전투완료 후 push)
- 적정보_신뢰도: 확실 / 불확실
- 전투 지속시간
- 전투 발생 날짜

## 적군 정보 처리 방식

적군 데이터는 정밀 정보가 아니라 현장 지휘관의 전투 직후 판단에 의존 — [[Objects/SituationReport\|SituationReport]] 중 report_type=전투완료로 push됨. 신뢰도가 "불확실"인 경우, [[Objects/Front\|Front]]의 상대적 우위 계산에서 더 보수적으로(낮은 가중치로) 반영해야 함. 이건 정밀한 적정보 분석이 본 프로젝트의 메인 범위가 아니라는 전제 하에, 현실적인 수준으로 단순화한 처리.

## 관계

- occurs_in → [[Front]]
- drives → [[Mission]]
- participants → [[Unit]] (양측, N:N)
- produces → [[Casualty]] (인명피해 발생 시)
- triggered_by ← [[SituationReport]] (report_type=전투완료)

## 비고

Front, Mission, Unit 세 객체가 모두 교차하는 지점(junction object). Battle 하나가 종료될 때마다 Unit의 Personnel/Resource 상태, Front의 상태, Mission의 달성도가 동시에 갱신되어야 함 — 이 트리거 로직이 알고리즘 설계의 핵심.
