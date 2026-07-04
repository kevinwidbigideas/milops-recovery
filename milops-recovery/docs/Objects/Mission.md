---
object_type: Mission
category: 전장
---

# Mission (미션)

## 속성

- mission_id
- front_id
- 수행 부대 id (N:N — 같은 전선의 여러 부대가 같은 미션을 공유 가능)
- 미션 내용
- 미션 달성도: 달성완료 / 진행중 / 포기
- 미션 중요도

## 관계

- located_in → [[Front]]
- assigned_to ← [[Unit]] (역방향, 다수, N:N)
- driven_by ← [[Battle]] (역방향)
- influences → [[Resource]] (보급 우선순위 참조 — 순환 구조의 한 축)

## 비고

N:N으로 확정. 예를 들어 "전략 요충지 탈환"이라는 같은 미션을 여러 부대가 동시에 공유 수행할 수 있음. 이 관계는 Casualty 후송 순위 계산에도 영향을 줌 — 같은 미션에서 발생한 부상자들을 단순 Triage 등급만으로 구분하지 않고, 어느 미션/전투에서 다쳤는지를 같이 고려해 큐가 한쪽으로 쏠리지 않게 함.
