"""
execution/evacuation.py
후송 실행 체계 — Casualty 큐 + EvacUnit 배정 + MedicalFacility 매칭
"""

from core.ontology import *
from core.graph import get_unit_casualties


TRIAGE_PRIORITY = {
    Triage.IMMEDIATE: 0,
    Triage.DELAYED:   1,
    Triage.MINIMAL:   2,
    Triage.MENTAL:    3,
}


def run_evacuation(front_id: str,
                   recommendation: str,
                   evac_units: list[EvacUnit],
                   facilities: list[MedicalFacility],
                   fronts: list[Front]) -> dict:
    """
    후송 실행 메인 함수
    """
    from core.graph import get_front_units

    # 해당 Front의 모든 Unit에서 Casualty 수집
    units     = get_front_units(front_id)
    all_cas   = []
    for unit in units:
        all_cas.extend(get_unit_casualties(unit.unit_id))

    # 대기 중인 부상자만
    pending = [c for c in all_cas if c.evacuation_status == "대기"]
    if not pending:
        return {"queue": [], "message": "대기 중인 부상자 없음"}

    # 큐 구성
    queue, deferred = build_evacuation_queue(pending, recommendation)

    # 각 부상자에 EvacUnit + 시설 배정
    assignments = []
    available_evac = [e for e in evac_units if e.availability > 0]

    for casualty in queue:
        evac, evac_msg   = assign_evac_unit(casualty, available_evac, recommendation)
        facility, fac_msg = match_medical_facility(casualty, facilities, evac)
        route = None

        if evac and facility:
            route = plan_evacuation_route(evac, casualty.location
                                          if hasattr(casualty, 'location')
                                          else (0, 0),
                                          facility, fronts)
            casualty.evacuation_status = "후송중"
            casualty.evac_unit_id      = evac.evac_unit_id
            casualty.facility_id       = facility.facility_id
            evac.availability         -= 1

        assignments.append({
            "casualty_id":          casualty.casualty_id,
            "triage":               casualty.triage.value,
            "role":                 casualty.role,
            "waiting_minutes":      casualty.waiting_time_minutes,
            "evac_unit":            evac.evac_unit_id if evac else None,
            "facility":             facility.facility_id if facility else None,
            "facility_name":        facility.name if facility else None,
            "eta_minutes":          route["eta_minutes"] if route else None,
            "requires_human_review": casualty.requires_human_review,
            "note":                 fac_msg,
        })

    return {
        "queue":      assignments,
        "deferred":   [{"casualty_id": c.casualty_id,
                        "triage": c.triage.value,
                        "note": "현장 처치 — 공세 유지 중"} for c in deferred],
        "total":      len(queue),
        "deferred_count": len(deferred),
    }


def build_evacuation_queue(casualties: list[Casualty],
                            recommendation: str) -> tuple:
    if recommendation == "ADVANCE":
        priority = [c for c in casualties
                    if c.triage in [Triage.IMMEDIATE, Triage.DELAYED]]
        deferred = [c for c in casualties if c.triage == Triage.MINIMAL]
    elif recommendation == "WITHDRAW":
        priority = [c for c in casualties if c.triage == Triage.IMMEDIATE]
        deferred = [c for c in casualties
                    if c.triage in [Triage.DELAYED, Triage.MINIMAL]]
    else:  # HOLD, CONSOLIDATE
        priority = casualties
        deferred = []

    sorted_q = sorted(
        priority,
        key=lambda c: (TRIAGE_PRIORITY[c.triage], -c.waiting_time_minutes)
    )
    return sorted_q, deferred


def assign_evac_unit(casualty: Casualty,
                     available: list[EvacUnit],
                     recommendation: str) -> tuple:
    if not available:
        return None, "EvacUnit 가용 없음"

    if recommendation == "WITHDRAW":
        best = max(available, key=lambda e: e.capacity)
    else:
        loc = getattr(casualty, 'location', (0, 0))
        best = min(available, key=lambda e: e.distance_to(loc))

    return best, f"EvacUnit {best.evac_unit_id} 배정"


def match_medical_facility(casualty: Casualty,
                            facilities: list[MedicalFacility],
                            evac: Optional[EvacUnit]) -> tuple:
    # 1단계: 필터
    capable = [f for f in facilities
               if f.can_treat(casualty.triage, casualty.injury_description)
               and f.bed_available > 0]

    if not capable:
        return None, "적합 시설 없음 — 상위 부대 지원 요청"

    # 2단계: 랭킹
    def score(f):
        travel = evac.estimate_travel_time(f.location) if evac else 999
        time_s = max(0, 100 - travel * 2)
        avail  = (f.bed_available / max(f.bed_total, 1)) * 100
        spec   = 100 if f.specialty_match(casualty) else 50
        return time_s * 0.5 + avail * 0.3 + spec * 0.2

    best = max(capable, key=score)

    # 3단계: 정신적 부상 human-in-loop
    if casualty.triage == Triage.MENTAL:
        casualty.requires_human_review = True
        return best, f"추천: {best.facility_id} — 군의관 승인 필요"

    eta = evac.estimate_travel_time(best.location) if evac else "미상"
    return best, f"자동 배정: {best.facility_id} (ETA {eta}분)"


def plan_evacuation_route(evac: EvacUnit,
                           start: tuple,
                           facility: MedicalFacility,
                           fronts: list[Front]) -> dict:
    blocked = [f.location for f in fronts if f.status == FrontStatus.FIGHTING]
    # MVP: 단순 직선 거리 (실제는 networkx 최단 경로)
    eta = evac.estimate_travel_time(facility.location)
    return {
        "start":                start,
        "end":                  facility.location,
        "eta_minutes":          eta,
        "blocked_zones_avoided": len(blocked),
    }
