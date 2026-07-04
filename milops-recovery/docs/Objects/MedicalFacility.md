---
object_type: MedicalFacility
category: 지원
---

# MedicalFacility (의료시설)

## 속성

- facility_id
- 가용도 (병상 등)
- 조치 가능한 부상 정도
- 조치 가능한 부상 내용
- 위치
- 연락망

## 관계

- receives → [[Casualty]] (다수, [[EvacUnit]]을 거쳐 도착)
