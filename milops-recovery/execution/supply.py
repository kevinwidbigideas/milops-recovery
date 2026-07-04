"""
execution/supply.py
보급/보충 실행 체계 — ReplenishmentBoard + SupplyConvoy + 왕복 최적화
"""

from core.ontology import *
from core.graph import (
    get_front_units, get_vacancies, get_critical_resources, G
)


def run_supply(front_id: str,
               recommendation: str,
               convoys: list[SupplyConvoy],
               evac_units: list[EvacUnit],
               fronts: list[Front],
               missions: list[Mission]) -> dict:
    """
    보급/보충 실행 메인 함수
    """
    # WITHDRAW 상황이면 보급 중단
    if recommendation == "WITHDRAW":
        for convoy in convoys:
            convoy.status = "복귀명령"
        return {"message": "WITHDRAW — SupplyConvoy 복귀 명령",
                "board": [], "dispatches": []}

    # ReplenishmentBoard 갱신
    units = get_front_units(front_id)
    board = build_replenishment_board(units, fronts, missions, recommendation)

    if not board:
        return {"message": "보충 필요 항목 없음", "board": [], "dispatches": []}

    # 왕복 최적화 먼저 시도
    returning = [e for e in evac_units if e.is_returning and e.can_carry_supply()]
    dispatches = []

    for item in board[:5]:
        optimized = try_round_trip(item, returning, fronts)
        if optimized["optimized"]:
            dispatches.append({
                "method":     "evac_return",
                "vehicle_id": optimized["vehicle_id"],
                "cargo":      item,
                "eta":        optimized["eta"],
                "note":       "후송 복귀 차량 활용 (왕복 최적화)",
            })
        else:
            convoy = select_convoy(convoys, fronts)
            if convoy:
                route = plan_supply_route(convoy, fronts)
                convoy.status = "출동중"
                dispatches.append({
                    "method":     "supply_convoy",
                    "vehicle_id": convoy.convoy_id,
                    "cargo":      item,
                    "eta":        route["eta_minutes"],
                    "note":       f"전투중 구역 {route['blocked_avoided']}개 회피",
                })

    return {
        "board":         board,
        "dispatches":    dispatches,
        "board_total":   len(board),
        "dispatch_count": len(dispatches),
    }


def get_all_front_vacancies_and_resources(front_id: str, fronts: list[Front], missions: list[Mission]) -> dict:
    units = get_front_units(front_id)
    result = {"vacancies": [], "critical_resources": [], "units": units,
              "fronts": fronts, "missions": missions}

    for unit in units:
        front   = next((f for f in fronts if f.front_id == front_id), None)
        mission = next((m for m in missions if unit.unit_id in m.assigned_unit_ids), None)
        for v in get_vacancies(unit.unit_id):
            result["vacancies"].append({
                "unit": unit, "front": front, "mission": mission, "vacancy": v
            })
        for r in get_critical_resources(unit.unit_id):
            result["critical_resources"].append({
                "unit": unit, "front": front, "mission": mission, "resource": r
            })

    return result


def build_replenishment_board(units: list[Unit],
                               fronts: list[Front],
                               missions: list[Mission],
                               recommendation: str) -> list:
    # Front ID를 그래프에서 직접 추출 (units가 비어도 front_id로 조회)
    front_id = fronts[0].front_id if fronts else "FRONT-A"
    graph_data = get_all_front_vacancies_and_resources(front_id, fronts, missions)

    items = []

    for entry in graph_data["vacancies"]:
        unit, front, mission, vacancy = entry["unit"], entry["front"], entry["mission"], entry["vacancy"]
        score = calc_priority(unit, front, mission, recommendation)
        items.append({
            "type":           "personnel",
            "unit_id":        unit.unit_id,
            "unit_name":      unit.name,
            "role":           vacancy.role,
            "priority_score": score,
            "reason":         build_reason(unit, front, mission, score),
        })

    for entry in graph_data["critical_resources"]:
        unit, front, mission, resource = entry["unit"], entry["front"], entry["mission"], entry["resource"]
        score = calc_priority(unit, front, mission, recommendation, resource_critical=True)
        items.append({
            "type":           "resource",
            "unit_id":        unit.unit_id,
            "unit_name":      unit.name,
            "resource_type":  resource.type,
            "quantity_pct":   round(resource.quantity_pct * 100, 1),
            "priority_score": score,
            "reason":         build_reason(unit, front, mission, score),
        })

    return sorted(items, key=lambda x: x["priority_score"], reverse=True)


def calc_priority(unit: Unit,
                  front: Optional[Front],
                  mission: Optional[Mission],
                  recommendation: str,
                  resource_critical: bool = False) -> float:

    front_score   = (front.strategic_value * 8 if front else 20)  # 0~40
    mission_score = (mission.importance * 8 if mission else 20)    # 0~40
    unit_score    = (1 - unit.combat_effectiveness) * 20           # 0~20

    from engine.decision import calc_sustainable_days
    days = calc_sustainable_days(unit.unit_id)

    urgency = 30 if days < 3 else 15 if days < 7 else 0

    rec_bonus = {
        "CONSOLIDATE": 20, "HOLD": 10,
        "ADVANCE": 5,      "WITHDRAW": 0,
    }.get(recommendation, 0)

    return front_score + mission_score + unit_score + urgency + rec_bonus


def build_reason(unit, front, mission, score) -> str:
    parts = []
    if front:
        parts.append(f"전선중요도{front.strategic_value}")
    if mission:
        parts.append(f"미션중요도{mission.importance}")
    parts.append(f"전투력{unit.combat_effectiveness*100:.0f}%")
    return " + ".join(parts) + f" → 점수{score:.0f}"


def try_round_trip(item: dict,
                   returning: list[EvacUnit],
                   fronts: list[Front]) -> dict:
    for evac in returning:
        if evac.return_route_passes_near(item["unit_id"]):
            return {
                "optimized":  True,
                "vehicle_id": evac.evac_unit_id,
                "eta":        evac.estimate_travel_time((0, 0)),
            }
    return {"optimized": False}


def select_convoy(convoys: list[SupplyConvoy],
                  fronts: list[Front]) -> Optional[SupplyConvoy]:
    available = [c for c in convoys if c.status == "대기"]
    return available[0] if available else None


def plan_supply_route(convoy: SupplyConvoy,
                      fronts: list[Front]) -> dict:
    blocked = [f for f in fronts if f.status == FrontStatus.FIGHTING]
    eta = convoy.estimate_travel_time_on_route(
        [f.location for f in fronts if f not in blocked]
    )
    return {
        "eta_minutes":    eta,
        "blocked_avoided": len(blocked),
    }
