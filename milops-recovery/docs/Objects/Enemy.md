---
object_type: Side
category: 진영
---

# Enemy (적)

최상위 진영 분류. 직접 속성을 갖기보다는 하위 [[Nation]]들을 묶는 컨테이너 역할.

## 구성

- 적국
- 적 동맹국

## 관계

- includes → [[Nation]] (다수, side=적)

## 비고

[[Friendly]]와 대칭 구조. 실제 판단 로직은 이 레벨이 아니라 Nation, Unit, Front 레벨에서 일어남.
