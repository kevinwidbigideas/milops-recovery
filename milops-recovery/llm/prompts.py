"""
llm/prompts.py
report_type별 프롬프트 템플릿
"""

SYSTEM_PROMPT = """당신은 군사 작전 보고를 구조화된 JSON으로 변환하는 파서입니다.

규칙:
1. 아래 스키마에 정의된 필드만 사용할 것
2. 이 부대의 권한 범위({echelon})를 벗어난 필드는 출력하지 말 것
3. 확실하지 않은 값은 null로 둘 것
4. JSON만 출력할 것, 다른 텍스트 절대 포함 금지
5. triage 값은 반드시 위급/중상/경상/정신적 중 하나

권한 범위: {echelon}
갱신 가능 객체: {allowed_objects}
"""

PERIODIC_SCHEMA = """
출력 JSON 스키마:
{
  "report_type": "정기",
  "unit_id": "string",
  "timestamp": "string",
  "unit_update": {
    "status": "Active|Critical|Withdrawn"
  },
  "personnel_updates": [
    {"role": "string", "status": "가용|부상|결원"}
  ],
  "resource_updates": [
    {"type": "탄약|식량|유류|의료물자", "quantity_remaining_pct": 0~100}
  ],
  "casualties": [
    {
      "role": "string",
      "triage": "위급|중상|경상|정신적",
      "injury_description": "string",
      "requires_human_review": false
    }
  ],
  "battle_update": null
}
"""

URGENT_SCHEMA = """
출력 JSON 스키마 (긴급 — 속도 최우선, Casualty/Resource 위주):
{
  "report_type": "긴급",
  "unit_id": "string",
  "timestamp": "string",
  "unit_update": {
    "status": "Active|Critical|Withdrawn"
  },
  "personnel_updates": [
    {"role": "string", "status": "가용|부상|결원"}
  ],
  "resource_updates": [
    {"type": "탄약|식량|유류|의료물자", "quantity_remaining_pct": 0~100}
  ],
  "casualties": [
    {
      "role": "string",
      "triage": "위급|중상|경상|정신적",
      "injury_description": "string",
      "requires_human_review": false
    }
  ],
  "battle_update": null
}
"""

BATTLE_END_SCHEMA = """
출력 JSON 스키마:
{
  "report_type": "전투완료",
  "unit_id": "string",
  "timestamp": "string",
  "battle_update": {
    "battle_id": "string",
    "status": "완료",
    "friendly_casualties": 0,
    "friendly_resource_consumed_pct": 0~100,
    "enemy_casualties_estimated": 0,
    "enemy_confidence": "확실|불확실"
  },
  "casualties": [
    {
      "role": "string",
      "triage": "위급|중상|경상|정신적",
      "injury_description": "string",
      "requires_human_review": false
    }
  ],
  "resource_updates": [
    {"type": "string", "quantity_remaining_pct": 0~100}
  ],
  "mission_update": null
}
"""

ECHELON_ALLOWED = {
    "분대":   ["Personnel", "Resource", "Casualty"],
    "소대":   ["Personnel", "Resource", "Casualty"],
    "중대":   ["Personnel", "Resource", "Casualty", "Unit", "Mission", "EvacUnit"],
    "대대이상": ["Personnel", "Resource", "Casualty", "Unit", "Mission",
               "EvacUnit", "Front", "Battle", "ReplenishmentBoard", "SupplyConvoy"],
}


def build_prompt(raw_text: str, report_type: str,
                 echelon: str, unit_id: str, timestamp: str) -> str:

    schema_map = {
        "정기":     PERIODIC_SCHEMA,
        "긴급":     URGENT_SCHEMA,
        "전투완료": BATTLE_END_SCHEMA,
    }

    system = SYSTEM_PROMPT.format(
        echelon=echelon,
        allowed_objects=", ".join(ECHELON_ALLOWED.get(echelon, []))
    )

    schema = schema_map.get(report_type, PERIODIC_SCHEMA)

    user = f"""
{schema}

report_type: {report_type}
unit_id: {unit_id}
timestamp: {timestamp}
보고 내용: {raw_text}
"""

    return system + "\n\n" + user


QA_PROMPT = """
아래 보고 내용과 파싱 결과가 일치하는지 확인하라.
불일치 항목이 있으면 수정해서 올바른 JSON만 반환하라.
일치하면 그대로 반환하라.
JSON만 출력할 것.

보고 내용: {raw_text}
파싱 결과: {parsed}
"""
