"""
data/scenarios.py
해커톤 데모 시나리오 6종 — milops_seed_data.json 기반
"""

# ── FRONT-A (북부 전선, 공세) ──────────────────────────────

SCENARIO_A1 = {
    "name": "시나리오 A-T1 — 긴급: RCIED 매복",
    "description": "1분대, RCIED 기폭 후 소화기 교전 — KIA 1·WIA 2, 탄약 위기",
    "raw_text": """
알파-1 → 상황 긴급 [SITREP-2026-017 기반]
040411Z 작전구역 내 RCIED 기폭 후 적 소화기 사격 연계 교전.
전사 1명 (소총수, 두부 관통상), 위급 1명 (무전병, 흉부 파편상), 경상 1명 (분대장, 좌측 하지 열상).
탄약 잔여 12%, 의료물자 20%. 즉시 MEDEVAC 및 탄약 지원 요청.
적 2명 교전 중 피해 확인 (불확실).
""",
    "report_type": "긴급",
    "unit_id": "C1-P1-S1",
    "expected_output": {
        "unit_status": "Critical",
        "casualties": 3,
        "recommendation": "HOLD",
    }
}

SCENARIO_A2 = {
    "name": "시나리오 A-T2 — 긴급: 로켓·박격포 집중 포격",
    "description": "1소대 전방기지, 20발+ 로켓·박격포 포격 — KIA 2·WIA 5, 다중 시설 피해 [ESCALATION]",
    "raw_text": """
알파-소대 → 긴급 [SITREP-2026-079 기반]
151140Z 북부 전방기지 추정 20발 이상 로켓·박격포 집중 포격.
다수 시설 피해. 전사 2명, 부상 5명.
레이더 역추적으로 발사 진지 1개소 타격 완료.
탄약 22%, 유류 18% 잔여. 보급 긴급 요청.
방어 진지 보강 중. 추가 포격 가능성 높음.
""",
    "report_type": "긴급",
    "unit_id": "C1-P1-S2",
    "expected_output": {
        "unit_status": "Critical",
        "casualties": 7,
        "recommendation": "CONSOLIDATE",
    }
}

SCENARIO_A3 = {
    "name": "시나리오 A-T3 — 긴급: 소대 진지 강습",
    "description": "1소대, 중화기·RPG 강습 — KIA 4·WIA 5, 항공지원 투입 [ESCALATION]",
    "raw_text": """
알파-소대 → 긴급 [SITREP-2026-089 기반]
170304Z 소대 방어 진지 적 중화기·RPG 지속 강습.
전사 4명, 부상 5명. 항공지원 투입으로 적 7명 사살·9명 부상.
탄약 8% 잔여. 즉각 탄약·의무 지원 필요.
차량 1대 주행 불가. 진지 50% 기능 유지 중.
""",
    "report_type": "긴급",
    "unit_id": "C1-P2-S1",
    "expected_output": {
        "unit_status": "Critical",
        "casualties": 9,
        "recommendation": "CONSOLIDATE",
    }
}

# ── FRONT-B (중부 전선, 방어) ──────────────────────────────

SCENARIO_B1 = {
    "name": "시나리오 B-T1 — 전투완료: L자형 매복 제압",
    "description": "4분대, L자형 매복 교전 + CAS 투입 후 거점 확보 — KIA 3·WIA 6, 적 7명 사살 [CRITICAL]",
    "raw_text": """
브라보-4 → 전투 완료 [SITREP-2026-082 기반]
152250Z 주보급로 L자형 매복 교전 종료. 적 분대+ 규모 RPG·교차사격 제압.
아군: 전사 3명, 중상 2명 (우측 상지 절단 포함), 경상 4명.
탄약 35% 소모. 차량 2대 RPG 피격 주행 불가.
CAS 투입으로 적 7명 사살·8명 부상 (확실). 목표 거점 80% 확보.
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

SCENARIO_B2 = {
    "name": "시나리오 B-T2 — 정기: 탄약·유류 임계",
    "description": "5분대, 박격포 수령 후 방어 진지 강화 중 — 탄약 22%·유류 14% 임계",
    "raw_text": """
찰리-1 → 정기 현황 보고 [SITREP-2026-091 기반]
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

SCENARIO_B3 = {
    "name": "시나리오 B-T3 — 전투완료: 복합 IED + 교전",
    "description": "6분대, 교량 하부 IED + 소화기 복합 공격 후 QRF 대응 — WIA 2",
    "raw_text": """
찰리-2 → 전투 완료 [SITREP-2026-088 기반]
162344Z 교량 하부 대형 IED 폭발 후 소화기 사격 연계 복합 공격.
아군: 전사 없음, 부상 2명 (경상).
QRF 즉각 대응, 적 교전 지속 없음.
탄약 55% 잔여. 차량 전원 주행 가능.
현재 구역 통제 유지 중. 추가 IED 수색 진행 예정.
""",
    "report_type": "전투완료",
    "unit_id": "C1-P3-S2",
    "expected_output": {
        "casualties": 2,
        "recommendation": "HOLD",
    }
}

ALL_SCENARIOS = [
    SCENARIO_A1,  # idx 0
    SCENARIO_B1,  # idx 1
    SCENARIO_A2,  # idx 2
    SCENARIO_B2,  # idx 3
    SCENARIO_A3,  # idx 4
    SCENARIO_B3,  # idx 5
]
