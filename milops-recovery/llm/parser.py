"""
llm/parser.py
SituationReport 파싱 메인 함수
Ollama structured output (Pydantic) + 계층별 QA 루프
"""

import json
import ollama
from datetime import datetime
from typing import Optional
from pydantic import BaseModel

from llm.prompts import build_prompt, ECHELON_ALLOWED
from llm.qa_loop import run_with_qa, MODELS
from core.graph import apply_parsed_data


# ── 부대 암호 매핑 ──────────────────────────────────────

CALLSIGN_MAP = {
    "알파-1":   "C1-P1-S1",
    "알파-2":   "C1-P1-S2",
    "브라보-1": "C1-P2-S1",
    "브라보-2": "C1-P2-S2",
    "찰리-1":   "C1-P3-S1",
    "찰리-2":   "C1-P3-S2",
    "델타":     "C2-P1-S1",
}

ECHELON_MAP = {
    "C1-P1-S1": "분대", "C1-P1-S2": "분대",
    "C1-P2-S1": "분대", "C1-P2-S2": "분대",
    "C1-P3-S1": "분대", "C1-P3-S2": "분대",
    "C1-P1":    "소대", "C1-P2":    "소대",
    "C1":       "중대",
    "B1":       "대대이상",
}


# ── Pydantic 출력 스키마 ────────────────────────────────

class CasualtyUpdate(BaseModel):
    role: str
    triage: str                         # 위급|중상|경상|정신적
    injury_description: Optional[str]
    requires_human_review: bool = False

class ResourceUpdate(BaseModel):
    type: str                            # 탄약|식량|유류|의료물자
    quantity_remaining_pct: float        # 0~100

class PersonnelUpdate(BaseModel):
    role: str
    status: str                          # 가용|부상|결원

class BattleUpdate(BaseModel):
    battle_id: Optional[str]
    status: str                          # 진행중|완료
    enemy_casualties_estimated: Optional[int]
    enemy_confidence: Optional[str]      # 확실|불확실

class UnitUpdate(BaseModel):
    status: Optional[str]                # Active|Critical|Withdrawn

class SitrepParsed(BaseModel):
    report_type: str
    unit_id: str
    timestamp: str
    unit_update: Optional[UnitUpdate]
    personnel_updates: list[PersonnelUpdate] = []
    resource_updates:  list[ResourceUpdate]  = []
    casualties:        list[CasualtyUpdate]  = []
    battle_update:     Optional[BattleUpdate]

# 긴급 보고용 경량 스키마
class UrgentParsed(BaseModel):
    report_type: str
    unit_id: str
    timestamp: str
    unit_status: Optional[str]
    casualties: list[CasualtyUpdate] = []
    critical_resource: Optional[ResourceUpdate]


# ── 부대 식별 ───────────────────────────────────────────

def identify_unit(raw_text: str) -> tuple[str, str]:
    for callsign, unit_id in CALLSIGN_MAP.items():
        if callsign in raw_text:
            echelon = ECHELON_MAP.get(unit_id, "분대")
            return unit_id, echelon
    return "UNKNOWN", "분대"


def detect_report_type(raw_text: str) -> str:
    urgent_kw    = ["긴급", "즉시", "위급", "SOS", "지원 요청"]
    battle_end_kw= ["전투 완료", "교전 종료", "전투종료", "작전 완료"]
    for kw in urgent_kw:
        if kw in raw_text: return "긴급"
    for kw in battle_end_kw:
        if kw in raw_text: return "전투완료"
    return "정기"


# ── 메인 파싱 함수 ──────────────────────────────────────

def parse_sitrep(
    raw_text: str,
    report_type: str = None,
    unit_id: str = None
) -> dict:
    """
    SituationReport 파싱 메인 함수
    1. 부대 식별 → echelon 확정
    2. report_type 감지
    3. 계층별 Generator/Judge QA 루프 실행
    4. 온톨로지 그래프 갱신
    """

    # 부대 식별
    if not unit_id:
        unit_id, echelon = identify_unit(raw_text)
    else:
        echelon = ECHELON_MAP.get(unit_id, "분대")

    # report_type 감지
    if not report_type:
        report_type = detect_report_type(raw_text)

    timestamp = datetime.now().isoformat()

    # 모든 report_type에 SitrepParsed 통일 (apply_parsed_data와 구조 일치)
    schema = SitrepParsed.model_json_schema()

    # 프롬프트 구성
    prompt = build_prompt(
        raw_text=raw_text,
        report_type=report_type,
        echelon=echelon,
        unit_id=unit_id,
        timestamp=timestamp
    )

    # QA 루프 실행 (계층별 Generator/Judge 자동 선택)
    qa_result = run_with_qa(
        prompt=prompt,
        echelon=echelon,
        schema=schema,
        context=raw_text,
        report_type=report_type
    )

    if not qa_result.output:
        return {
            "error": "파싱 실패",
            "raw_text": raw_text,
            "status": "수동검토필요"
        }

    # 온톨로지 그래프 갱신
    update_result = apply_parsed_data(qa_result.output, echelon)

    return {
        "parsed":        qa_result.output,
        "echelon":       echelon,
        "report_type":   report_type,
        "qa": {
            "passed":    qa_result.passed,
            "retries":   qa_result.retries,
            "feedback":  qa_result.judge_feedback,
            "generator": MODELS[{"분대": "fast", "소대": "fast",
                                  "중대": "fast", "대대이상": "mid"}.get(echelon, "fast")],
            "judge":     MODELS[{"중대": "mid", "대대이상": "strong"}.get(echelon, "")]
                         if echelon in ["중대", "대대이상"] else None,
        },
        "graph_updates": update_result,
        "status":        "완료"
    }
