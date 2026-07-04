---
object_type: Front
category: 전장
---

# Front (전선)

## 속성

- front_id
- 위치
- 전략적 중요도
- posture: Offensive(공세) / Defensive(방어) / Delay(지연) / Withdrawal(철수)
- 상태: 전투중 / 소강상태 / 아군점거 / 적군점거
- 상대적 우위 (파생값, 양측 Battle 결과로부터 계산)

## 관계

- hosts → [[Battle]] (다수)
- influences → [[Mission]] (우선순위 참조)
- influences → [[Resource]] (보급 우선순위 참조)

## 비고

중앙 결심지원 엔진이 "상대적 우위" 판단을 내릴 때 가장 먼저 참조하는 객체. Front의 상태와 우위가 갱신되면 그 아래 모든 Unit의 보급/철수 권고에 연쇄적으로 영향을 줌.

posture는 판단 엔진의 기준점(baseline)이 됨. 같은 종합 점수라도 posture에 따라 권고가 달라짐 — 공세 중인 Front에서 HOLD는 "일단 멈춰라"이고, 방어 중인 Front에서 HOLD는 "잘 하고 있다"는 뜻이라 의미가 완전히 다름. posture별 가중치(w_mission/w_force/w_advantage)와 임계치는 [[판단엔진-알고리즘-설계]] 참고.
