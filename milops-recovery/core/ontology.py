"""
core/ontology.py
Semantic Layer — 온톨로지 객체 클래스 정의
설계 문서: 00-온톨로지-개요.md
"""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


# ── Enums ──────────────────────────────────────────────

class Side(Enum):
    FRIENDLY = "friendly"
    ENEMY = "enemy"

class NationStatus(Enum):
    ACTIVE       = "전투참가"
    POSSIBLE     = "참가가능성있음"
    WATCHING     = "주시중"
    UNLIKELY     = "참여가능성낮음"

class Echelon(Enum):
    BATTALION  = "대대"
    COMPANY    = "중대"
    PLATOON    = "소대"
    SQUAD      = "분대"

class UnitStatus(Enum):
    ACTIVE     = "Active"
    CRITICAL   = "Critical"
    WITHDRAWN  = "Withdrawn"

class Posture(Enum):
    OFFENSIVE  = "Offensive"
    DEFENSIVE  = "Defensive"
    DELAY      = "Delay"
    WITHDRAWAL = "Withdrawal"

class FrontStatus(Enum):
    FIGHTING   = "전투중"
    LULL       = "소강상태"
    FRIENDLY   = "아군점거"
    ENEMY      = "적군점거"

class Triage(Enum):
    IMMEDIATE  = "위급"
    DELAYED    = "중상"
    MINIMAL    = "경상"
    MENTAL     = "정신적"

class PersonnelStatus(Enum):
    AVAILABLE  = "가용"
    INJURED    = "부상"
    VACANT     = "결원"

class MissionStatus(Enum):
    ACHIEVED   = "달성완료"
    ONGOING    = "진행중"
    ABANDONED  = "포기"

class ReportType(Enum):
    PERIODIC   = "정기"
    URGENT     = "긴급"
    BATTLE_END = "전투완료"

class Recommendation(Enum):
    ADVANCE     = "ADVANCE"
    HOLD        = "HOLD"
    CONSOLIDATE = "CONSOLIDATE"
    WITHDRAW    = "WITHDRAW"

class Confidence(Enum):
    CERTAIN   = "확실"
    UNCERTAIN = "불확실"


# ── 객체 클래스 ────────────────────────────────────────

@dataclass
class Nation:
    nation_id: str
    name: str
    side: Side
    total_military: int
    deployed_military: int
    available_military: int
    status: NationStatus


@dataclass
class Personnel:
    personnel_id: str
    unit_id: str
    role: str                        # 무전병, 전차병, 소총수 등
    status: PersonnelStatus = PersonnelStatus.AVAILABLE


@dataclass
class Resource:
    resource_id: str
    unit_id: str
    type: str                        # 탄약, 식량, 유류, 의료물자
    quantity_current: float
    quantity_threshold: float        # 위험 임계치
    replenishment_priority: int = 0  # 파생값

    @property
    def quantity_pct(self) -> float:
        return self.quantity_current / max(self.quantity_threshold * 2, 1)

    @property
    def is_critical(self) -> bool:
        return self.quantity_current < self.quantity_threshold


@dataclass
class Casualty:
    casualty_id: str
    unit_id: str
    role: str
    triage: Triage
    injury_description: str
    battle_id: str
    occurred_at: str                 # timestamp
    waiting_time_minutes: int = 0
    evac_unit_id: Optional[str] = None
    facility_id: Optional[str] = None
    requires_human_review: bool = False
    evacuation_status: str = "대기"  # 대기/후송중/완료


@dataclass
class Unit:
    unit_id: str
    name: str
    nation_id: str
    echelon: Echelon
    parent_unit_id: Optional[str]    # 상위 부대 (소대→중대)
    commander: str
    location: tuple                  # (x, y) 좌표
    personnel_total: int
    personnel_available: int
    status: UnitStatus = UnitStatus.ACTIVE
    recommendation: Optional[str] = None
    comms_status: str = "정상"

    @property
    def combat_effectiveness(self) -> float:
        return self.personnel_available / max(self.personnel_total, 1)

    @property
    def sustainable_days(self) -> float:
        # 실제로는 Resource 데이터와 합산 — 여기선 placeholder
        return getattr(self, "_sustainable_days", 7.0)


@dataclass
class MedicalFacility:
    facility_id: str
    name: str
    location: tuple
    bed_total: int
    bed_available: int
    specialty: list[str]             # ["외과", "내과", "정신건강"]
    contact: str

    def can_treat(self, triage: Triage, injury_type: str) -> bool:
        if triage == Triage.MENTAL:
            return "정신건강" in self.specialty
        if triage == Triage.IMMEDIATE:
            return "외과" in self.specialty
        return True

    def specialty_match(self, casualty: Casualty) -> bool:
        if casualty.triage == Triage.MENTAL:
            return "정신건강" in self.specialty
        return True


@dataclass
class EvacUnit:
    evac_unit_id: str
    location: tuple
    availability: int                # 가용 인원
    capacity: int                    # 수송 가능 인원
    roster: list[str]
    contact: str
    is_returning: bool = False
    origin_unit_id: Optional[str] = None
    cargo_capacity: float = 100.0    # 왕복 적재 가능 중량

    def distance_to(self, target_location: tuple) -> float:
        return ((self.location[0] - target_location[0])**2 +
                (self.location[1] - target_location[1])**2) ** 0.5

    def estimate_travel_time(self, target_location: tuple) -> int:
        return int(self.distance_to(target_location) * 5)  # 분 단위

    def can_carry_supply(self) -> bool:
        return self.cargo_capacity > 0

    def return_route_passes_near(self, unit_id: str) -> bool:
        # 단순화: 항상 True (MVP)
        return True


@dataclass
class SupplyConvoy:
    convoy_id: str
    current_location: tuple
    capacity: float
    status: str = "대기"             # 대기/출동중/도착완료
    cargo: list = field(default_factory=list)

    def estimate_travel_time_on_route(self, route: list) -> int:
        return len(route) * 10       # 경유지당 10분 (단순화)


@dataclass
class Front:
    front_id: str
    name: str
    location: tuple
    strategic_value: int             # 1~5
    posture: Posture
    status: FrontStatus
    relative_advantage: float = 0.5  # 0~1, 파생값


@dataclass
class Battle:
    battle_id: str
    front_id: str
    mission_id: str
    friendly_unit_ids: list[str]
    enemy_unit_ids: list[str]
    friendly_casualties: int = 0
    friendly_resource_consumed: float = 0.0
    enemy_casualties_estimated: int = 0
    enemy_resources_estimated: float = 0.0
    enemy_confidence: Confidence = Confidence.UNCERTAIN
    duration_hours: float = 0.0
    occurred_at: str = ""
    status: str = "진행중"


@dataclass
class Mission:
    mission_id: str
    front_id: str
    assigned_unit_ids: list[str]
    description: str
    completion_rate: float           # 0.0~1.0
    importance: int                  # 1~5
    status: MissionStatus = MissionStatus.ONGOING


@dataclass
class SituationReport:
    report_id: str
    unit_id: str
    timestamp: str
    report_type: ReportType
    raw_text: str
    parsed_data: Optional[dict] = None
