"""
data/mock_history.py
과거 Battle 히스토리 (CBR + 가중치 보정용)
+ 두 전선 통합 데모 시나리오
"""

# ── 과거 Battle 히스토리 (10개) ────────────────────────
# CBR 유사 사례 참조, 가중치/임계치 자동 보정에 사용

MOCK_BATTLE_HISTORY = [
    {
        "battle_id": "B-001", "date": "2024-01-15",
        "posture": "Offensive",
        "mission_completion": 0.30, "combat_effectiveness": 0.45,
        "resource_level": 0.35, "relative_advantage": 0.55,
        "sustainable_days": 3, "enemy_confidence": "불확실",
        "mission_score": 24.0, "force_score": 32.5, "advantage_score": 33.0,
        "total_score": 28.9,
        "decision": "HOLD", "outcome": "실패",
        "mission_achieved": False, "loss_rate": 0.38,
        "note": "탄약 부족 상태에서 공세 유지 → 전선 붕괴"
    },
    {
        "battle_id": "B-002", "date": "2024-02-03",
        "posture": "Offensive",
        "mission_completion": 0.70, "combat_effectiveness": 0.80,
        "resource_level": 0.72, "relative_advantage": 0.68,
        "sustainable_days": 12, "enemy_confidence": "확실",
        "mission_score": 56.0, "force_score": 76.8, "advantage_score": 68.0,
        "total_score": 65.2,
        "decision": "ADVANCE", "outcome": "성공",
        "mission_achieved": True, "loss_rate": 0.09,
        "note": "충분한 전투력과 물자로 공세 성공"
    },
    {
        "battle_id": "B-003", "date": "2024-02-18",
        "posture": "Defensive",
        "mission_completion": 0.50, "combat_effectiveness": 0.60,
        "resource_level": 0.55, "relative_advantage": 0.48,
        "sustainable_days": 7, "enemy_confidence": "불확실",
        "mission_score": 40.0, "force_score": 57.5, "advantage_score": 28.8,
        "total_score": 43.1,
        "decision": "HOLD", "outcome": "부분성공",
        "mission_achieved": True, "loss_rate": 0.22,
        "note": "방어 전선 유지 — 적 정보 불확실하나 HOLD 성공"
    },
    {
        "battle_id": "B-004", "date": "2024-03-05",
        "posture": "Offensive",
        "mission_completion": 0.55, "combat_effectiveness": 0.50,
        "resource_level": 0.38, "relative_advantage": 0.60,
        "sustainable_days": 4, "enemy_confidence": "불확실",
        "mission_score": 44.0, "force_score": 35.8, "advantage_score": 36.0,
        "total_score": 39.8,
        "decision": "CONSOLIDATE", "outcome": "성공",
        "mission_achieved": True, "loss_rate": 0.11,
        "note": "보급 후 재공세 — 지속가능일 확보 후 목표 달성"
    },
    {
        "battle_id": "B-005", "date": "2024-03-15",
        "posture": "Offensive",
        "mission_completion": 0.48, "combat_effectiveness": 0.52,
        "resource_level": 0.40, "relative_advantage": 0.58,
        "sustainable_days": 5, "enemy_confidence": "확실",
        "mission_score": 38.4, "force_score": 40.2, "advantage_score": 58.0,
        "total_score": 43.5,
        "decision": "HOLD", "outcome": "실패",
        "mission_achieved": False, "loss_rate": 0.41,
        "note": "물자 부족 상태에서 HOLD 선택 → 지속가능일 소진"
    },
    {
        "battle_id": "B-006", "date": "2024-04-02",
        "posture": "Offensive",
        "mission_completion": 0.50, "combat_effectiveness": 0.55,
        "resource_level": 0.42, "relative_advantage": 0.60,
        "sustainable_days": 4, "enemy_confidence": "확실",
        "mission_score": 40.0, "force_score": 38.3, "advantage_score": 60.0,
        "total_score": 44.1,
        "decision": "CONSOLIDATE", "outcome": "성공",
        "mission_achieved": True, "loss_rate": 0.12,
        "note": "CONSOLIDATE 후 보급 완료 → 재공세 성공"
    },
    {
        "battle_id": "B-007", "date": "2024-04-18",
        "posture": "Offensive",
        "mission_completion": 0.52, "combat_effectiveness": 0.58,
        "resource_level": 0.44, "relative_advantage": 0.62,
        "sustainable_days": 5, "enemy_confidence": "불확실",
        "mission_score": 41.6, "force_score": 42.4, "advantage_score": 37.2,
        "total_score": 40.8,
        "decision": "CONSOLIDATE", "outcome": "성공",
        "mission_achieved": True, "loss_rate": 0.08,
        "note": "보급 대기 중 캐스케이드 결원 보충 → 전투력 회복"
    },
    {
        "battle_id": "B-008", "date": "2024-05-01",
        "posture": "Defensive",
        "mission_completion": 0.40, "combat_effectiveness": 0.35,
        "resource_level": 0.28, "relative_advantage": 0.35,
        "sustainable_days": 2, "enemy_confidence": "확실",
        "mission_score": 32.0, "force_score": 14.8, "advantage_score": 35.0,
        "total_score": 25.2,
        "decision": "WITHDRAW", "outcome": "부분성공",
        "mission_achieved": False, "loss_rate": 0.18,
        "note": "지속가능일 2일 → 즉시 철수, 손실 최소화"
    },
    {
        "battle_id": "B-009", "date": "2024-05-20",
        "posture": "Delay",
        "mission_completion": 0.60, "combat_effectiveness": 0.65,
        "resource_level": 0.58, "relative_advantage": 0.45,
        "sustainable_days": 8, "enemy_confidence": "불확실",
        "mission_score": 48.0, "force_score": 60.2, "advantage_score": 27.0,
        "total_score": 48.1,
        "decision": "HOLD", "outcome": "성공",
        "mission_achieved": True, "loss_rate": 0.14,
        "note": "지연 작전 성공 — 시간 벌기 목표 달성"
    },
    {
        "battle_id": "B-010", "date": "2024-06-08",
        "posture": "Offensive",
        "mission_completion": 0.85, "combat_effectiveness": 0.75,
        "resource_level": 0.68, "relative_advantage": 0.72,
        "sustainable_days": 15, "enemy_confidence": "확실",
        "mission_score": 68.0, "force_score": 72.2, "advantage_score": 72.0,
        "total_score": 70.5,
        "decision": "ADVANCE", "outcome": "성공",
        "mission_achieved": True, "loss_rate": 0.06,
        "note": "전면 공세 — 전투력/물자/우위 모두 충분"
    },
]


# ── 두 전선 통합 데모 시나리오 ─────────────────────────
#
# 전선 A (Offensive) — 북부 요충지 탈환 작전
# 전선 B (Defensive) — 중부 전선 고수 작전
#
# 전체 흐름:
# T1: 두 전선 동시 상황 발생
# T2: 판단 엔진 → A: CONSOLIDATE, B: HOLD
# T3: 후송 + 보급 실행 (왕복 최적화 포함)
# T4: 상황 갱신 후 재판단 (A 회복 확인)

DEMO_SCENARIOS = {

    # ─────────────────────────────────────────────────
    # 전선 A (Offensive) 시나리오 3단계
    # ─────────────────────────────────────────────────

    "A-T1": {
        "label":       "전선A · T1 · 긴급",
        "front_id":    "FRONT-A",
        "report_type": "긴급",
        "unit_id":     "C1-P1-S1",
        "raw_text": """
알파-1 → 긴급상황
교전 중. 무전병 포함 3명 부상.
위급 1명 (무전병 / 복부 관통상), 중상 2명.
탄약 15% 잔여. 현재 교전 지속 중. 즉각 지원 요청.
""",
        "expected": {
            "casualties": 3,
            "critical_resource": "탄약",
            "unit_status": "Critical",
        },
        "demo_note": "전선A 1분대 전투 중 대규모 피해 발생 — 시스템이 즉각 후송 큐 구성"
    },

    "A-T2": {
        "label":       "전선A · T2 · 전투완료",
        "front_id":    "FRONT-A",
        "report_type": "전투완료",
        "unit_id":     "C1-P1-S1",
        "raw_text": """
알파-1 → 전투 완료
교전 종료. 목표 지점 A-1 확보 (전체의 60%).
아군 위급 1명, 중상 2명, 경상 1명.
탄약 12% 잔여. 유류 45%.
적 분대 규모, 사살 3명 추정 (불확실).
추가 전투 지속 불가. 보급 및 의무 지원 요청.
""",
        "expected": {
            "mission_completion": 0.60,
            "battle_status": "완료",
            "enemy_confidence": "불확실",
            "recommendation": "CONSOLIDATE",
        },
        "demo_note": "전선A 판단 → CONSOLIDATE (유사 사례 B-004, B-006, B-007 참조, 유사도 87~91%)"
    },

    "A-T3": {
        "label":       "전선A · T3 · 정기",
        "front_id":    "FRONT-A",
        "report_type": "정기",
        "unit_id":     "C1-P1-S1",
        "raw_text": """
알파-1 → 정기 현황 보고
보급 및 인원 보충 완료. 가용 인원 6명 (무전병 임시 충원 완료).
탄약 72%, 식량 80%, 의료물자 65% 확보.
소강 상태 유지 중. 재공세 준비 가능 상태.
미션 달성도 60% 유지, 추가 전진 가능 판단.
""",
        "expected": {
            "resource_level": "회복",
            "recommendation": "ADVANCE",
        },
        "demo_note": "보급 완료 후 재판단 → ADVANCE (전투력 회복 확인)"
    },

    # ─────────────────────────────────────────────────
    # 전선 B (Defensive) 시나리오 3단계
    # ─────────────────────────────────────────────────

    "B-T1": {
        "label":       "전선B · T1 · 정기",
        "front_id":    "FRONT-B",
        "report_type": "정기",
        "unit_id":     "C1-P3-S1",
        "raw_text": """
찰리-1 → 정기 현황 보고
인원 현황: 가용 5명, 이상 없음.
탄약 62%, 식량 75%, 유류 58% 잔여.
현재 소강 상태. 방어 진지 구축 완료.
미션 진행 중 (방어선 유지 55% 달성 추정).
특이사항 없음.
""",
        "expected": {
            "unit_status": "Active",
            "recommendation": "HOLD",
        },
        "demo_note": "전선B 방어 전선 안정 — HOLD 유지, 별도 보급 불필요"
    },

    "B-T2": {
        "label":       "전선B · T2 · 긴급",
        "front_id":    "FRONT-B",
        "report_type": "긴급",
        "unit_id":     "C1-P3-S1",
        "raw_text": """
찰리-1 → 긴급상황
적 기습 발생. 소대장 중상 (두부 부상).
현재 교전 중. 인원 4명 가용.
탄약 48% 잔여. 소대장 후송 요청.
지휘 공백 발생 — 인접 부대 지원 요청.
""",
        "expected": {
            "casualties": 1,
            "triage": "중상",
            "cascade_needed": "소대장",
            "recommendation": "HOLD",
        },
        "demo_note": "전선B 소대장 부상 — 캐스케이드로 인접 부대 지휘관 임시 충원 시도"
    },

    "B-T3": {
        "label":       "전선B · T3 · 전투완료",
        "front_id":    "FRONT-B",
        "report_type": "전투완료",
        "unit_id":     "C1-P3-S1",
        "raw_text": """
찰리-1 → 전투 완료
적 기습 격퇴. 방어선 유지 완료.
아군 소대장 중상 (후송 중).
탄약 35% 잔여.
적 분대 규모 접촉, 사살 1명 확실, 2명 추정 (불확실).
방어 미션 달성도 80% — 전선 유지 성공.
""",
        "expected": {
            "mission_completion": 0.80,
            "battle_status": "완료",
            "recommendation": "HOLD",
            "evac_return_optimization": True,
        },
        "demo_note": "전선B 전투 완료 — EVAC-02 복귀편에 탄약+충원병력 적재 (왕복 최적화)"
    },

    # ─────────────────────────────────────────────────
    # 통합 시나리오 — 두 전선 동시 비교 판단
    # ─────────────────────────────────────────────────

    "INTEGRATED": {
        "label": "통합 비교 — 전선A(공세) vs 전선B(방어)",
        "demo_note": """
[데모 클라이맥스 화면]

전선A (Offensive) — 종합점수 41.2
  → CONSOLIDATE
  → 유사 사례: B-004(91%), B-006(88%), B-007(85%)
  → 후송: 위급1명 EVAC-01 → 제1야전병원 (ETA 18분)
  → 보급: CONV-01 탄약 출동 (ETA 32분)

전선B (Defensive) — 종합점수 54.8
  → HOLD
  → 유사 사례: B-003(89%), B-009(82%)
  → 후송: 소대장 중상 EVAC-02 → 제2의무대 (ETA 24분)
  → 왕복 최적화: EVAC-02 복귀 시 탄약+충원병 적재
    (별도 SupplyConvoy 출동 1건 절약)

→ 같은 시간대에 두 전선이 다른 작전 상황
→ 판단 결과가 다르고 (CONSOLIDATE vs HOLD)
→ 실행 방식도 다르게 나오는 것을 한 화면에 비교
"""
    },
}


# 데모 실행 순서 (권장)
DEMO_SEQUENCE = [
    ("A-T1", "전선A 긴급 발생"),
    ("B-T1", "전선B 정기 보고"),
    ("A-T2", "전선A 전투 완료 + 판단"),
    ("B-T2", "전선B 적 기습 긴급"),
    ("INTEGRATED", "두 전선 통합 비교 판단"),
    ("A-T3", "전선A 보급 완료 후 재판단"),
    ("B-T3", "전선B 전투 완료 + 왕복 최적화"),
]
