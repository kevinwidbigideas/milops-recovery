"""
core/graph.py
온톨로지 그래프 CRUD — networkx 기반
"""

import networkx as nx
from core.ontology import *


# 전역 그래프 인스턴스
G = nx.MultiDiGraph()


# ── 노드 추가 ──────────────────────────────────────────

def add_node(obj):
    """객체를 그래프 노드로 추가"""
    node_id = get_node_id(obj)
    G.add_node(node_id, data=obj, type=type(obj).__name__)
    return node_id


def get_node_id(obj) -> str:
    """객체 타입별 고유 ID 반환"""
    id_map = {
        Nation:          lambda o: f"nation:{o.nation_id}",
        Unit:            lambda o: f"unit:{o.unit_id}",
        Personnel:       lambda o: f"personnel:{o.personnel_id}",
        Resource:        lambda o: f"resource:{o.resource_id}",
        Casualty:        lambda o: f"casualty:{o.casualty_id}",
        MedicalFacility: lambda o: f"facility:{o.facility_id}",
        EvacUnit:        lambda o: f"evac:{o.evac_unit_id}",
        SupplyConvoy:    lambda o: f"convoy:{o.convoy_id}",
        Front:           lambda o: f"front:{o.front_id}",
        Battle:          lambda o: f"battle:{o.battle_id}",
        Mission:         lambda o: f"mission:{o.mission_id}",
        SituationReport: lambda o: f"sitrep:{o.report_id}",
    }
    return id_map[type(obj)](obj)


def add_edge(from_obj, to_obj, relation: str, **attrs):
    """두 객체 사이에 관계(엣지) 추가"""
    from_id = get_node_id(from_obj)
    to_id   = get_node_id(to_obj)
    G.add_edge(from_id, to_id, relation=relation, **attrs)


# ── 조회 ──────────────────────────────────────────────

def get_obj(node_id: str):
    """노드 ID로 객체 반환"""
    if node_id in G.nodes:
        return G.nodes[node_id]["data"]
    return None


def get_unit(unit_id: str) -> Optional[Unit]:
    return get_obj(f"unit:{unit_id}")


def get_front(front_id: str) -> Optional[Front]:
    return get_obj(f"front:{front_id}")


def get_unit_personnel(unit_id: str) -> list[Personnel]:
    """Unit에 소속된 모든 Personnel 반환"""
    return [
        G.nodes[n]["data"]
        for n in G.successors(f"unit:{unit_id}")
        if G.nodes[n]["type"] == "Personnel"
    ]


def get_unit_resources(unit_id: str) -> list[Resource]:
    """Unit에 소속된 모든 Resource 반환"""
    return [
        G.nodes[n]["data"]
        for n in G.successors(f"unit:{unit_id}")
        if G.nodes[n]["type"] == "Resource"
    ]


def get_unit_casualties(unit_id: str) -> list[Casualty]:
    """Unit에서 발생한 모든 Casualty 반환"""
    return [
        G.nodes[n]["data"]
        for n in G.successors(f"unit:{unit_id}")
        if G.nodes[n]["type"] == "Casualty"
    ]


def get_front_units(front_id: str) -> list[Unit]:
    """Front에 위치한 모든 Unit 반환"""
    return [
        G.nodes[n]["data"]
        for n in G.predecessors(f"front:{front_id}")
        if G.nodes[n]["type"] == "Unit"
    ]


def get_unit_missions(unit_id: str) -> list[Mission]:
    """Unit이 수행 중인 Mission 반환"""
    return [
        G.nodes[n]["data"]
        for n in G.successors(f"unit:{unit_id}")
        if G.nodes[n]["type"] == "Mission"
    ]


def get_vacancies(unit_id: str) -> list[Personnel]:
    """결원 상태인 Personnel 반환"""
    return [
        p for p in get_unit_personnel(unit_id)
        if p.status == PersonnelStatus.VACANT
    ]


def get_critical_resources(unit_id: str) -> list[Resource]:
    """임계치 미만 Resource 반환"""
    return [
        r for r in get_unit_resources(unit_id)
        if r.is_critical
    ]


def get_sibling_units(unit_id: str) -> list[Unit]:
    """
    같은 상위 Unit에 소속된 형제 부대 반환
    캐스케이드 1차 매칭에 사용
    """
    unit = get_unit(unit_id)
    if not unit or not unit.parent_unit_id:
        return []

    parent_node = f"unit:{unit.parent_unit_id}"
    return [
        G.nodes[n]["data"]
        for n in G.successors(parent_node)
        if G.nodes[n]["type"] == "Unit"
        and n != f"unit:{unit_id}"
    ]


def get_mission_shared_units(unit_id: str) -> list[Unit]:
    """
    같은 Mission을 공유하는 다른 Unit 반환
    캐스케이드 2차 매칭에 사용
    """
    missions = get_unit_missions(unit_id)
    shared = []
    for mission in missions:
        for uid in mission.assigned_unit_ids:
            if uid != unit_id:
                u = get_unit(uid)
                if u:
                    shared.append(u)
    return shared


# ── 갱신 ──────────────────────────────────────────────

def update_node(obj):
    """객체 데이터 갱신"""
    node_id = get_node_id(obj)
    if node_id in G.nodes:
        G.nodes[node_id]["data"] = obj


def apply_parsed_data(parsed: dict, echelon: str):
    """
    LLM 파싱 결과(JSON)를 그래프에 반영
    echelon에 따라 write 권한 범위가 다름
    """
    unit_id = parsed.get("unit_id")
    unit = get_unit(unit_id)
    if not unit:
        return {"error": f"unit_id {unit_id} 없음"}

    updated = []

    # Personnel 갱신 (모든 계층)
    for p_update in parsed.get("personnel_updates", []):
        for p in get_unit_personnel(unit_id):
            if p.role == p_update["role"]:
                p.status = PersonnelStatus(p_update["status"])
                update_node(p)
                updated.append(f"Personnel {p.personnel_id} 갱신")

    # Resource 갱신 (모든 계층)
    for r_update in parsed.get("resource_updates", []):
        for r in get_unit_resources(unit_id):
            if r.type == r_update["type"]:
                r.quantity_current = r.quantity_threshold * 2 * r_update["quantity_remaining_pct"] / 100
                update_node(r)
                updated.append(f"Resource {r.resource_id} 갱신")

    # Casualty 신규 생성 (모든 계층)
    for i, c_data in enumerate(parsed.get("casualties", [])):
        casualty = Casualty(
            casualty_id=f"CAS-{unit_id}-{parsed['timestamp']}-{i}",
            unit_id=unit_id,
            role=c_data.get("role", "미상"),
            triage=Triage(c_data["triage"]),
            injury_description=c_data.get("injury_description", ""),
            battle_id=(parsed.get("battle_update") or {}).get("battle_id", ""),
            occurred_at=parsed["timestamp"],
            requires_human_review=c_data.get("requires_human_review", False)
        )
        add_node(casualty)
        add_edge(unit, casualty, "has")
        updated.append(f"Casualty {casualty.casualty_id} 생성")

    # Unit 상태 갱신 (중대 이상)
    if echelon in ["중대", "대대이상"] and parsed.get("unit_update"):
        unit.status = UnitStatus((parsed["unit_update"] or {}).get("status", "Active"))
        update_node(unit)
        updated.append(f"Unit {unit_id} 상태 갱신")

    # Front/Battle 갱신 (대대 이상)
    if echelon == "대대이상" and "battle_update" in parsed:
        update_battle_from_parsed(parsed, unit_id)
        updated.append("Battle 갱신 + Front/Mission 재계산")

    # 중대 이상은 Unit 기반 sustainable_days 재계산
    if echelon in ["중대", "대대이상"]:
        recalculate_unit_sustainable_days(unit_id)
        updated.append(f"Unit {unit_id} sustainable_days 재계산")

    return {"updated": updated}


# ── Battle / Front / Mission 재계산 ───────────────────

def update_battle_from_parsed(parsed: dict, unit_id: str):
    b_data = parsed.get("battle_update")
    if not b_data:
        return

    battle_id = b_data.get("battle_id") or f"B-{unit_id}-{parsed['timestamp']}"
    existing = get_obj(f"battle:{battle_id}")

    if existing:
        existing.status = b_data.get("status", "완료")
        existing.enemy_casualties_estimated = b_data.get("enemy_casualties_estimated") or 0
        existing.enemy_confidence = Confidence(
            b_data.get("enemy_confidence") or "불확실"
        )
        update_node(existing)
        front_id = existing.front_id
        mission_id = existing.mission_id
    else:
        unit = get_unit(unit_id)
        front_id = getattr(unit, "front_id", "FRONT-A") if unit else "FRONT-A"
        mission_id = b_data.get("mission_id", "M001")

        battle = Battle(
            battle_id=battle_id,
            front_id=front_id,
            mission_id=mission_id,
            friendly_unit_ids=[unit_id],
            enemy_unit_ids=[],
            friendly_casualties=len(parsed.get("casualties", [])),
            friendly_resource_consumed=b_data.get("friendly_resource_consumed_pct") or 0,
            enemy_casualties_estimated=b_data.get("enemy_casualties_estimated") or 0,
            enemy_confidence=Confidence(b_data.get("enemy_confidence") or "불확실"),
            occurred_at=parsed["timestamp"],
            status=b_data.get("status", "완료"),
        )
        add_node(battle)
        front = get_front(front_id)
        if front:
            add_edge(battle, front, "occurs_in")
        unit_obj = get_unit(unit_id)
        if unit_obj:
            add_edge(unit_obj, battle, "participates_in")

    recalculate_front_state(front_id)
    recalculate_unit_sustainable_days(unit_id)

    battle_outcome = b_data.get("status", "완료")
    outcome_map = {"완료": "성공", "부분완료": "부분성공", "실패": "실패"}
    recalculate_mission_completion(mission_id, outcome_map.get(battle_outcome, "성공"))


def recalculate_front_state(front_id: str):
    front = get_front(front_id)
    if not front:
        return

    battles = [
        G.nodes[n]["data"]
        for n in G.predecessors(f"front:{front_id}")
        if G.nodes[n].get("type") == "Battle"
    ]
    if battles:
        recent = sorted(battles, key=lambda b: b.occurred_at, reverse=True)[:3]
        friendly_loss = sum(b.friendly_casualties for b in recent)
        enemy_loss    = sum(b.enemy_casualties_estimated for b in recent)
        total         = friendly_loss + enemy_loss
        front.relative_advantage = round(enemy_loss / total, 2) if total > 0 else 0.5

    units = get_front_units(front_id)
    if units:
        avg_effectiveness = sum(u.combat_effectiveness for u in units) / len(units)
        if avg_effectiveness < 0.3:
            front.status = FrontStatus.ENEMY
        elif avg_effectiveness < 0.5:
            front.status = FrontStatus.FIGHTING
        else:
            front.status = FrontStatus.FIGHTING

    update_node(front)


def recalculate_unit_sustainable_days(unit_id: str):
    unit = get_unit(unit_id)
    if not unit:
        return

    resources = get_unit_resources(unit_id)
    avg_resource = (
        sum(r.quantity_pct for r in resources) / len(resources)
        if resources else 1.0
    )
    days = round((unit.combat_effectiveness * 0.6 + avg_resource * 0.4) * 14, 1)
    unit._sustainable_days = days
    update_node(unit)


def recalculate_mission_completion(mission_id: str, battle_outcome: str):
    mission_node = f"mission:{mission_id}"
    if mission_node not in G.nodes:
        return

    mission = G.nodes[mission_node]["data"]
    delta = {"성공": 0.2, "부분성공": 0.1, "실패": -0.05}.get(battle_outcome, 0)
    mission.completion_rate = round(
        max(0.0, min(1.0, mission.completion_rate + delta)), 2
    )
    update_node(mission)


# ── 초기화 ────────────────────────────────────────────

def init_graph(state: dict):
    """
    data/mock_state.py의 초기 상태로 그래프 초기화
    """
    G.clear()

    for nation in state.get("nations", []):
        add_node(nation)

    for unit in state.get("units", []):
        add_node(unit)
        nation = next((n for n in state["nations"] if n.nation_id == unit.nation_id), None)
        if nation:
            add_edge(unit, nation, "belongs_to")
        if unit.parent_unit_id:
            parent = get_unit(unit.parent_unit_id)
            if parent:
                add_edge(parent, unit, "parent_of")

    for p in state.get("personnel", []):
        add_node(p)
        unit = get_unit(p.unit_id)
        if unit:
            add_edge(unit, p, "has")

    for r in state.get("resources", []):
        add_node(r)
        unit = get_unit(r.unit_id)
        if unit:
            add_edge(unit, r, "has")

    for front in state.get("fronts", []):
        add_node(front)

    for mission in state.get("missions", []):
        add_node(mission)
        front = get_front(mission.front_id)
        if front:
            add_edge(mission, front, "located_in")
        for uid in mission.assigned_unit_ids:
            u = get_unit(uid)
            if u:
                add_edge(u, mission, "assigned_to")
                if front:
                    add_edge(u, front, "located_in")

    for facility in state.get("facilities", []):
        add_node(facility)

    for evac in state.get("evac_units", []):
        add_node(evac)

    for convoy in state.get("convoys", []):
        add_node(convoy)

    return f"그래프 초기화 완료: {G.number_of_nodes()}개 노드, {G.number_of_edges()}개 엣지"
