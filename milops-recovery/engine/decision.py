"""
engine/scoring.py + engine/decision.py 통합
판단 엔진 — Front/Unit 레벨 권고 출력
"""

from core.ontology import *
from core.graph import (
    get_front_units, get_unit_resources,
    get_unit_personnel, get_vacancies, get_critical_resources
)
from engine.cbr import find_similar_battles

# ── 가중치 초기값 ──────────────────────────────────────

POSTURE_WEIGHTS = {
    Posture.OFFENSIVE: {
        "w_mission": 0.50, "w_force": 0.30, "w_advantage": 0.20,
        "thresholds": {"ADVANCE": 70, "HOLD": 50, "CONSOLIDATE": 30}
    },
    Posture.DEFENSIVE: {
        "w_mission": 0.20, "w_force": 0.40, "w_advantage": 0.40,
        "thresholds": {"HOLD": 60, "CONSOLIDATE": 40}
    },
    Posture.DELAY: {
        "w_mission": 0.10, "w_force": 0.50, "w_advantage": 0.40,
        "thresholds": {"HOLD": 40}
    },
    Posture.WITHDRAWAL: {
        "w_mission": 0.10, "w_force": 0.60, "w_advantage": 0.30,
        "thresholds": {}
    },
}


# ── 점수 계산 ──────────────────────────────────────────

def calc_mission_score(completion: float, importance: int) -> float:
    w = {1: 0.6, 2: 0.7, 3: 0.8, 4: 0.9, 5: 1.0}[importance]
    return completion * w * 100


def calc_force_score(effectiveness: float,
                     resource_level: float,
                     sustainable_days: float) -> float:
    base = (effectiveness * 0.6 + resource_level * 0.4) * 100
    if sustainable_days < 3:   penalty = 30
    elif sustainable_days < 7: penalty = 15
    else:                      penalty = 0
    return max(0, base - penalty)


def calc_advantage_score(relative_advantage: float,
                         confidence: Confidence) -> float:
    conf_weight = 1.0 if confidence == Confidence.CERTAIN else 0.6
    return relative_advantage * conf_weight * 100


def calc_resource_level(unit_id: str) -> float:
    resources = get_unit_resources(unit_id)
    if not resources:
        return 1.0
    return sum(r.quantity_pct for r in resources) / len(resources)


def calc_sustainable_days(unit_id: str) -> float:
    resources = get_unit_resources(unit_id)
    unit = get_unit_data(unit_id)
    if not resources or not unit:
        return 7.0
    avg_resource = sum(r.quantity_pct for r in resources) / len(resources)
    effectiveness = unit.combat_effectiveness
    return round((avg_resource * 0.5 + effectiveness * 0.5) * 14, 1)


def get_unit_data(unit_id: str):
    from core.graph import get_unit
    return get_unit(unit_id)


# ── Front 레벨 판단 ────────────────────────────────────

def front_decision(front: Front, mission: Mission,
                   battle_history: list) -> dict:

    posture  = front.posture
    weights  = get_weights(posture, battle_history)
    thresholds = get_thresholds(posture, battle_history)

    units = get_front_units(front.front_id)
    if not units:
        return {"error": "Front에 Unit 없음"}

    avg_effectiveness = sum(u.combat_effectiveness for u in units) / len(units)
    avg_resource      = sum(calc_resource_level(u.unit_id) for u in units) / len(units)
    avg_sustainable   = sum(calc_sustainable_days(u.unit_id) for u in units) / len(units)

    m_score = calc_mission_score(mission.completion_rate, mission.importance)
    f_score = calc_force_score(avg_effectiveness, avg_resource, avg_sustainable)
    a_score = calc_advantage_score(
        front.relative_advantage,
        Confidence.UNCERTAIN  # 기본값 — Battle 갱신 시 업데이트
    )

    total = (m_score * weights["w_mission"] +
             f_score * weights["w_force"] +
             a_score * weights["w_advantage"])

    # sustainable_days override 안전장치
    if avg_sustainable < 2:
        rec    = "WITHDRAW"
        reason = f"전투지속가능일 {avg_sustainable:.1f}일 미만 — 즉시 철수 필요"
    elif avg_sustainable < 5 and total < 60:
        rec    = "CONSOLIDATE"
        reason = f"전투지속가능일 {avg_sustainable:.1f}일, 보급 없이 지속 불가"
    else:
        rec, reason = score_to_recommendation(total, posture, thresholds,
                                               avg_sustainable, m_score, f_score, a_score)

    similar = find_similar_battles(
        mission_completion=mission.completion_rate,
        combat_effectiveness=avg_effectiveness,
        resource_level=avg_resource,
        relative_advantage=front.relative_advantage,
        sustainable_days=avg_sustainable,
        posture=posture,
        battle_history=battle_history
    )

    return {
        "front_id": front.front_id,
        "posture": posture.value,
        "scores": {
            "mission":    round(m_score, 1),
            "force":      round(f_score, 1),
            "advantage":  round(a_score, 1),
            "total":      round(total, 1),
        },
        "recommendation": rec,
        "reason": reason,
        "similar_cases": similar[:3],
        "confidence": _calc_confidence(similar),
    }


def score_to_recommendation(total, posture, thresholds,
                             sustainable_days, m, f, a) -> tuple[str, str]:
    th = thresholds

    if posture == Posture.OFFENSIVE:
        if total >= th.get("ADVANCE", 70):     rec = "ADVANCE"
        elif total >= th.get("HOLD", 50):      rec = "HOLD"
        elif total >= th.get("CONSOLIDATE", 30): rec = "CONSOLIDATE"
        else:                                   rec = "WITHDRAW"

    elif posture == Posture.DEFENSIVE:
        if total >= th.get("HOLD", 60):        rec = "HOLD"
        elif total >= th.get("CONSOLIDATE", 40): rec = "CONSOLIDATE"
        else:                                   rec = "WITHDRAW"

    elif posture == Posture.DELAY:
        if total >= th.get("HOLD", 40):        rec = "HOLD"
        else:                                   rec = "WITHDRAW"

    else:  # WITHDRAWAL
        rec = "WITHDRAW"

    reason = _build_front_reason(rec, total, m, f, a, sustainable_days)
    return rec, reason


def _build_front_reason(rec, total, m, f, a, days) -> str:
    parts = []
    if f < 40:  parts.append(f"전투력 {f:.0f}점 — 심각")
    if a < 40:  parts.append(f"상대우위 {a:.0f}점 — 열세")
    if m < 40:  parts.append(f"미션 진척 {m:.0f}점 — 부진")
    if days < 7: parts.append(f"지속가능일 {days:.1f}일")
    return " / ".join(parts) if parts else f"종합점수 {total:.0f}점"


def _calc_confidence(similar: list) -> str:
    if not similar: return "낮음"
    top = similar[0].get("similarity", 0)
    if top >= 90:   return "높음"
    elif top >= 75: return "중간"
    return "낮음"


# ── Unit 레벨 판단 ─────────────────────────────────────

def unit_decision(unit: Unit, front_rec: str) -> dict:

    resources   = get_unit_resources(unit.unit_id)
    resource_lvl = (sum(r.quantity_pct for r in resources) / len(resources)
                    if resources else 1.0)
    sustainable  = calc_sustainable_days(unit.unit_id)
    f_score      = calc_force_score(unit.combat_effectiveness,
                                    resource_lvl, sustainable)
    vacancies    = get_vacancies(unit.unit_id)
    critical_res = get_critical_resources(unit.unit_id)

    # Front 권고 + Unit 상태 → Unit 권고
    rec, action = _unit_rec_from_front(front_rec, f_score)

    # 캐스케이드 매칭 트리거
    cascade = None
    if vacancies and rec in ["CONSOLIDATE", "HOLD"]:
        cascade = _trigger_cascade(unit, vacancies)

    return {
        "unit_id":              unit.unit_id,
        "unit_name":            unit.name,
        "front_recommendation": front_rec,
        "unit_recommendation":  rec,
        "action":               action,
        "force_score":          round(f_score, 1),
        "sustainable_days":     sustainable,
        "vacancies":            [v.role for v in vacancies],
        "critical_resources":   [r.type for r in critical_res],
        "cascade_matching":     cascade,
        "reason":               _build_unit_reason(unit, f_score,
                                                    sustainable, vacancies, critical_res),
    }


def _unit_rec_from_front(front_rec: str, f_score: float) -> tuple[str, str]:
    if front_rec == "ADVANCE":
        if f_score >= 60:   return "ADVANCE",     "공세 유지"
        elif f_score >= 40: return "HOLD",         "현 위치 유지, 인접 부대 지원"
        else:               return "CONSOLIDATE",  "캐스케이드 보충 후 대기"
    elif front_rec == "HOLD":
        if f_score >= 50:   return "HOLD",         "현 전선 유지"
        elif f_score >= 30: return "CONSOLIDATE",  "보급/보충 요청"
        else:               return "WITHDRAW",     "전선 교체 또는 후방 이동"
    elif front_rec == "CONSOLIDATE":
        if f_score >= 40:   return "CONSOLIDATE",  "현 위치 유지, 보급 대기"
        else:               return "WITHDRAW",     "즉시 후방 이동"
    else:  # WITHDRAW
        return "WITHDRAW", "철수 순서 배정 대기"


def _trigger_cascade(unit: Unit, vacancies: list) -> dict:
    from core.graph import get_sibling_units, get_mission_shared_units

    for vacancy in vacancies:
        # 1차: 같은 소대 내 형제 분대
        for sibling in get_sibling_units(unit.unit_id):
            sibling_personnel = get_unit_personnel(sibling.unit_id)
            match = next((p for p in sibling_personnel
                          if p.role == vacancy.role
                          and p.status == PersonnelStatus.AVAILABLE), None)
            if match:
                return {
                    "vacancy_role": vacancy.role,
                    "matched_from": sibling.unit_id,
                    "match_type":   "같은 소대 내",
                    "personnel_id": match.personnel_id,
                }

        # 2차: 같은 Mission 공유 부대
        for shared in get_mission_shared_units(unit.unit_id):
            shared_personnel = get_unit_personnel(shared.unit_id)
            match = next((p for p in shared_personnel
                          if p.role == vacancy.role
                          and p.status == PersonnelStatus.AVAILABLE), None)
            if match:
                return {
                    "vacancy_role": vacancy.role,
                    "matched_from": shared.unit_id,
                    "match_type":   "같은 Mission 라인",
                    "personnel_id": match.personnel_id,
                }

    return {"vacancy_role": vacancies[0].role if vacancies else None,
            "matched_from": None,
            "match_type":   "매칭 실패 — ReplenishmentBoard로 이관"}


def _build_unit_reason(unit, f_score, days, vacancies, critical_res) -> str:
    parts = []
    if unit.combat_effectiveness < 0.5:
        parts.append(f"가용전투력 {unit.combat_effectiveness*100:.0f}%")
    if critical_res:
        parts.append(f"물자부족: {', '.join(r.type for r in critical_res)}")
    if days < 5:
        parts.append(f"지속가능일 {days:.1f}일")
    if vacancies:
        parts.append(f"결원: {', '.join(v.role for v in vacancies)}")
    return " / ".join(parts) if parts else "정상 전투 가능"


# ── 가중치/임계치 (방식 1, 2) ──────────────────────────

def get_weights(posture: Posture, battle_history: list) -> dict:
    """과거 데이터 10개 이상이면 상관관계로 가중치 보정"""
    battles = [b for b in battle_history if b.get("posture") == posture.value]
    if len(battles) < 10:
        return POSTURE_WEIGHTS[posture]

    try:
        from scipy.stats import pearsonr
        results = [b["mission_achieved"] * 0.7 + (1 - b["loss_rate"]) * 0.3
                   for b in battles]
        w1 = abs(pearsonr([b["mission_score"] for b in battles],   results)[0])
        w2 = abs(pearsonr([b["force_score"] for b in battles],     results)[0])
        w3 = abs(pearsonr([b["advantage_score"] for b in battles], results)[0])
        total = w1 + w2 + w3
        return {"w_mission": w1/total, "w_force": w2/total, "w_advantage": w3/total}
    except Exception:
        return POSTURE_WEIGHTS[posture]


def get_thresholds(posture: Posture, battle_history: list) -> dict:
    """과거 성공 케이스로 임계치 자동 도출"""
    battles = [b for b in battle_history if b.get("posture") == posture.value]
    if len(battles) < 10:
        return POSTURE_WEIGHTS[posture]["thresholds"]

    try:
        import numpy as np
        successful = [b["total_score"] for b in battles
                      if b.get("mission_achieved") and b.get("loss_rate", 1) < 0.3]
        if len(successful) < 5:
            return POSTURE_WEIGHTS[posture]["thresholds"]
        advance = np.percentile(successful, 20)
        return {
            "ADVANCE":     round(advance, 1),
            "HOLD":        round(advance * 0.7, 1),
            "CONSOLIDATE": round(advance * 0.45, 1),
        }
    except Exception:
        return POSTURE_WEIGHTS[posture]["thresholds"]


# ── 판단 엔진 QA 연동 (대대이상 전용) ───────────────────

def front_decision_with_qa(
    front,
    mission,
    battle_history: list,
    use_qa: bool = True
) -> dict:
    """
    판단 엔진 출력에 QA Judge 루프 적용
    Generator: gemma4:26b-a4b (front_decision)
    Judge:     qwen3:30b      (judge_decision)
    대대이상 계층에서만 작동
    """
    from llm.qa_loop import judge_decision, MODELS

    # Generator: 기존 판단 엔진
    result = front_decision(front, mission, battle_history)
    if not use_qa:
        return result

    from engine.decision import calc_resource_level, calc_sustainable_days
    front_state = {
        "front_id":           front.front_id,
        "posture":            front.posture.value,
        "relative_advantage": front.relative_advantage,
        "mission_completion": mission.completion_rate,
        "mission_importance": mission.importance,
    }

    # Judge: qwen3:30b가 gemma 출력을 교차 검증
    verdict = judge_decision(
        decision_output=result,
        front_state=front_state,
        battle_history=battle_history
    )

    result["qa"] = {
        "passed":             verdict.get("pass", True),
        "score":              verdict.get("score", 0),
        "feedback":           verdict.get("feedback", ""),
        "recommended_change": verdict.get("recommended_change"),
        "risk_flags":         verdict.get("risk_flags", []),
        "generator":          MODELS["mid"],    # gemma4:26b-a4b
        "judge":              MODELS["strong"],  # qwen3:30b
    }

    # Judge가 권고 변경을 제안하면 반영
    if verdict.get("recommended_change"):
        result["original_recommendation"] = result["recommendation"]
        result["recommendation"]          = verdict["recommended_change"]
        result["reason"] = (
            f"[Judge 수정] {verdict['feedback']}\n"
            f"원래 권고: {result['original_recommendation']}"
        )

    return result
