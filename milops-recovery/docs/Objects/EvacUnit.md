---
object_type: EvacUnit
category: 지원
---

# EvacUnit (후송부대)

## 속성

- evac_unit_id
- 위치
- 가용도
- 로스터 (다음으로 후송을 지원할 부대원)
- 실무자 연락망

## 관계

- transports → [[Casualty]] (다수)
- routes_to → [[MedicalFacility]]

## 비고

부상자 후송(전선→후방)만 전담. 물자·충원인력 수송(후방→전선)은 [[Objects/SupplyConvoy\|SupplyConvoy]] 참고 — 별도 객체로 분리.
