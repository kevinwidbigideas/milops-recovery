"""
api/main.py
FastAPI 서버 — 전체 파이프라인 엔드포인트
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from core.graph import init_graph, get_front, get_unit, G
from data.mock_state import get_mock_state
from data.mock_history import MOCK_BATTLE_HISTORY
from data.scenarios import ALL_SCENARIOS
from llm.parser import parse_sitrep
from engine.decision import front_decision, unit_decision
from execution.evacuation import run_evacuation
from execution.supply import run_supply

app = FastAPI(title="MilOps-Recovery API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── 초기화 ────────────────────────────────────────────

@app.on_event("startup")
def startup():
    state = get_mock_state()
    result = init_graph(state)
    print("[STARTUP] graph initialized")


# ── 요청/응답 모델 ─────────────────────────────────────

class SitrepRequest(BaseModel):
    raw_text: str
    report_type: Optional[str] = None
    unit_id: Optional[str] = None


class DecisionRequest(BaseModel):
    front_id: str
    mission_id: str


# ── 엔드포인트 ────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "MilOps-Recovery 가동 중"}


@app.post("/sitrep")
def submit_sitrep(req: SitrepRequest):
    """
    전황 보고 수신 → LLM 파싱 → 온톨로지 갱신
    """
    result = parse_sitrep(
        raw_text=req.raw_text,
        report_type=req.report_type,
        unit_id=req.unit_id,
    )
    return result


@app.post("/decide")
def run_decision(req: DecisionRequest):
    """
    판단 엔진 실행 → Front + Unit 레벨 권고 출력
    """
    from data.mock_state import get_mock_state
    state = get_mock_state()

    front   = get_front(req.front_id)
    mission = next((m for m in state["missions"]
                    if m.mission_id == req.mission_id), None)

    if not front or not mission:
        return {"error": "Front 또는 Mission 없음"}

    front_result = front_decision(front, mission, MOCK_BATTLE_HISTORY)
    front_rec    = front_result["recommendation"]

    from core.graph import get_front_units
    units       = get_front_units(req.front_id)
    unit_results = [unit_decision(u, front_rec) for u in units]

    return {
        "front":  front_result,
        "units":  unit_results,
    }


@app.post("/execute")
def run_execution(front_id: str, recommendation: str):
    """
    후송 + 보급 실행 체계 동시 실행
    """
    from data.mock_state import get_mock_state
    state = get_mock_state()

    evac_result = run_evacuation(
        front_id=front_id,
        recommendation=recommendation,
        evac_units=state["evac_units"],
        facilities=state["facilities"],
        fronts=state["fronts"],
    )

    supply_result = run_supply(
        front_id=front_id,
        recommendation=recommendation,
        convoys=state["convoys"],
        evac_units=state["evac_units"],
        fronts=state["fronts"],
        missions=state["missions"],
    )

    return {
        "recommendation": recommendation,
        "evacuation":     evac_result,
        "supply":         supply_result,
    }


@app.get("/state")
def get_state():
    """현재 온톨로지 그래프 요약 — 프론트엔드 폴링용"""
    from core.graph import get_front_units, get_unit_personnel, get_unit_resources, get_unit_casualties

    state = get_mock_state()
    fronts_out = []
    for front in state["fronts"]:
        units = get_front_units(front.front_id)
        units_out = []
        for u in units:
            personnel = get_unit_personnel(u.unit_id)
            resources  = get_unit_resources(u.unit_id)
            casualties = get_unit_casualties(u.unit_id)
            units_out.append({
                "unit_id":            u.unit_id,
                "name":               u.name,
                "echelon":            u.echelon.value,
                "combat_effectiveness": round(u.combat_effectiveness, 2),
                "headcount_current":  u.personnel_available,
                "headcount_total":    u.personnel_total,
                "personnel_summary": {
                    "available": sum(1 for p in personnel if p.status.value == "가용"),
                    "injured":   sum(1 for p in personnel if p.status.value == "부상"),
                    "vacant":    sum(1 for p in personnel if p.status.value == "결원"),
                },
                "resources": [
                    {"type": r.type, "pct": round(r.quantity_pct * 100, 1), "critical": r.is_critical}
                    for r in resources
                ],
                "casualties_count": len(casualties),
            })
        fronts_out.append({
            "front_id":           front.front_id,
            "name":               front.name,
            "posture":            front.posture.value if hasattr(front.posture, 'value') else str(front.posture),
            "status":             front.status.value if hasattr(front.status, 'value') else str(front.status),
            "relative_advantage": front.relative_advantage,
            "units":              units_out,
        })
    return {
        "graph_nodes": G.number_of_nodes(),
        "graph_edges": G.number_of_edges(),
        "fronts": fronts_out,
    }


@app.get("/scenarios")
def get_scenarios():
    """데모 시나리오 목록"""
    return ALL_SCENARIOS


@app.post("/demo/{scenario_idx}")
def run_demo_scenario(scenario_idx: int):
    """
    시나리오 A(0)/B(1)/C(2) 전체 파이프라인 실행
    sitrep → decide → execute 한 번에
    """
    if scenario_idx >= len(ALL_SCENARIOS):
        return {"error": "시나리오 없음"}

    scenario = ALL_SCENARIOS[scenario_idx]

    # 1단계: 파싱
    parse_result = parse_sitrep(
        raw_text=scenario["raw_text"],
        report_type=scenario["report_type"],
        unit_id=scenario["unit_id"],
    )

    # 2단계: 판단
    from data.mock_state import get_mock_state
    state   = get_mock_state()
    front   = state["fronts"][0]
    mission = state["missions"][0]
    front_result = front_decision(front, mission, MOCK_BATTLE_HISTORY)
    recommendation = front_result.get("recommendation", "CONSOLIDATE")

    # 3단계: 실행
    evac_result   = run_evacuation("FRONT-A", recommendation,
                                   state["evac_units"], state["facilities"],
                                   state["fronts"])
    supply_result = run_supply("FRONT-A", recommendation,
                               state["convoys"], state["evac_units"],
                               state["fronts"], state["missions"])

    return {
        "scenario":    scenario["name"],
        "step1_parse": parse_result,
        "step2_decide": front_result,
        "step3_execute": {
            "evacuation": evac_result,
            "supply":     supply_result,
        },
    }
