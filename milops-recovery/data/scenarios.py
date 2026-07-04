"""
data/scenarios.py
해커톤 데모 시나리오 3종
실제 시드 데이터(milops_seed_data.json) 기반으로 현실감 강화
"""

SCENARIO_A = {
    "name": "시나리오 A — 긴급 보고",
    "description": "알파-1 분대 매복 공격 중 KIA 1명·WIA 2명 + 탄약 위기 — 즉각 후송 및 증원 요청",
    "raw_text": """
알파-1 → 상황 긴급
040411Z 작전구역 내 매복 공격 발생. RCIED 기폭 후 적 소화기 사격 연계 교전.
전사 1명 (소총수, 두부 관통상), 위급 1명 (무전병, 흉부 파편상), 경상 1명 (분대장, 좌측 하지 열상).
탄약 잔여 12%, 의료물자 20%. 즉시 MEDEVAC 및 탄약 지원 요청.
적 2명 교전 중 피해 확인 (불확실).
""",
    "report_type": "긴급",
    "unit_id": "C1-P1-S1",
    "expected_output": {
        "unit_status": "Critical",
        "casualties": 3,
        "recommendation": "CONSOLIDATE",
    }
}

SCENARIO_B = {
    "name": "시나리오 B — 전투 완료",
    "description": "브라보-2, L자형 매복 교전 완료 — CAS 지원 후 진지 확보, 전투 종료 보고",
    "raw_text": """
브라보-2 → 전투 완료
152250Z 주보급로 IVO 교전 종료. 적 분대 규모 L자형 매복 제압.
아군: 전사 1명 (소총수), 중상 1명 (기관총 사수, 우측 상지 절단), 경상 2명.
탄약 38% 소모. 차량 1대 RPG 피격 주행 불가.
CAS (근접항공지원) 투입으로 적 7명 사살 추정 (확실). 목표 거점 80% 확보.
후속 부대 대기 요청.
""",
    "report_type": "전투완료",
    "unit_id": "C1-P2-S2",
    "expected_output": {
        "mission_completion": 0.80,
        "battle_status": "완료",
        "enemy_confidence": "확실",
    }
}

SCENARIO_C = {
    "name": "시나리오 C — 정기 보고",
    "description": "찰리-1, 간접사격 이후 방어 진지 강화 중 — 탄약·유류 임계 수준, 보급 요청",
    "raw_text": """
찰리-1 → 정기 현황 보고
171122Z 기준 정기 보고.
인원: 가용 4명, 의무병 경상 (후송 불필요), 무전병 부상 (중등도, 임무 가능).
탄약 22%, 유류 14% 잔여. 의료물자 45%.
전방 FOB 81mm 박격포 3발 수령 (외곽 착탄, 피해 없음). 현재 소강 상태.
방어 진지 구축 중, 미션 달성도 50% 추정.
보급 최우선: 탄약·유류. 추가 요청: 의무 지원 인력.
""",
    "report_type": "정기",
    "unit_id": "C1-P3-S1",
    "expected_output": {
        "resource_critical": ["탄약", "유류"],
        "recommendation": "CONSOLIDATE",
    }
}

ALL_SCENARIOS = [SCENARIO_A, SCENARIO_B, SCENARIO_C]
