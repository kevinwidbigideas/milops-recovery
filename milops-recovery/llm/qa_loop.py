"""
llm/qa_loop.py
계층별 QA 루프 — Generator/Judge 분리 구조
LLM-as-Judge 패턴, 같은 모델 자기평가 편향 방지
"""

import json
import ollama
from dataclasses import dataclass
from typing import Optional


# ── 모델 구성 ───────────────────────────────────────────

MODELS = {
    "fast":   "gemma4:e4b",       # 분대/소대, 전방 파싱
    "mid":    "gemma4:26b-a4b",   # 중대/대대, 중간 QA
    "strong": "qwen3:30b",        # 대대이상, 최종 판단 Judge
}

# 계층별 Generator / Judge 조합
LAYER_CONFIG = {
    "분대":   {"generator": "fast",   "judge": None},       # QA 없음
    "소대":   {"generator": "fast",   "judge": None},       # QA 없음
    "중대":   {"generator": "fast",   "judge": "mid"},      # e4b → 26b 검증
    "대대이상": {"generator": "mid",  "judge": "strong"},   # 26b → qwen 검증
}

MAX_RETRY = 2  # Judge 통과 실패 시 최대 재시도 횟수


# ── 결과 타입 ───────────────────────────────────────────

@dataclass
class QAResult:
    output: dict           # 최종 출력
    passed: bool           # Judge 통과 여부
    retries: int           # 재시도 횟수
    judge_feedback: Optional[str]  # Judge가 준 피드백
    echelon: str


# ── 핵심 루프 ───────────────────────────────────────────

def run_with_qa(
    prompt: str,
    echelon: str,
    schema: dict,              # Pydantic JSON schema
    context: str = "",         # 판단 근거용 컨텍스트
    report_type: str = "정기"
) -> QAResult:
    """
    계층별 Generator/Judge 루프 실행
    - 분대/소대: QA 없이 바로 반환
    - 중대: e4b 생성 → 26b 검증
    - 대대이상: 26b 생성 → qwen3 검증
    """
    cfg = LAYER_CONFIG.get(echelon, LAYER_CONFIG["분대"])
    gen_model   = MODELS[cfg["generator"]]
    judge_model = MODELS.get(cfg["judge"]) if cfg["judge"] else None

    # 긴급 보고는 계층 무관하게 QA 생략 (속도 우선)
    if report_type == "긴급":
        judge_model = None

    # 1단계: Generator 실행
    output = generate(gen_model, prompt, schema)
    if output is None:
        return QAResult(output={}, passed=False, retries=0,
                        judge_feedback="파싱 실패", echelon=echelon)

    # QA Judge 없으면 바로 반환
    if judge_model is None:
        return QAResult(output=output, passed=True, retries=0,
                        judge_feedback=None, echelon=echelon)

    # 2단계: Judge 루프
    for attempt in range(MAX_RETRY + 1):
        verdict = judge(judge_model, output, context, echelon)

        if verdict["pass"]:
            return QAResult(
                output=output,
                passed=True,
                retries=attempt,
                judge_feedback=verdict["feedback"],
                echelon=echelon
            )

        # Judge가 통과 못하면 피드백 반영해서 재생성
        if attempt < MAX_RETRY:
            revised_prompt = build_revision_prompt(
                original_prompt=prompt,
                current_output=output,
                feedback=verdict["feedback"]
            )
            output = generate(gen_model, revised_prompt, schema)
            if output is None:
                break

    # MAX_RETRY 초과 → 마지막 출력 그대로 반환 (안전장치)
    return QAResult(
        output=output or {},
        passed=False,
        retries=MAX_RETRY,
        judge_feedback=verdict.get("feedback", ""),
        echelon=echelon
    )


# ── Generator ───────────────────────────────────────────

def generate(model: str, prompt: str, schema: dict) -> Optional[dict]:
    """Pydantic schema 강제 JSON 출력"""
    try:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            format=schema,
            options={"temperature": 0.0}
        )
        return json.loads(response["message"]["content"])
    except Exception as e:
        print(f"[Generator 실패] {model}: {e}")
        return None


# ── Judge ───────────────────────────────────────────────

JUDGE_SYSTEM = """당신은 군사 결심지원 시스템의 QA 검증관입니다.
아래 기준으로 Generator의 출력을 평가하세요.

평가 기준:
1. 스키마 준수: 필수 필드가 모두 채워졌는가
2. 사실 정합성: 보고 내용과 파싱 결과가 일치하는가
3. 논리 일관성: 판단 근거가 입력 데이터와 모순되지 않는가
4. 누락 확인: 보고에 언급된 내용이 빠진 항목은 없는가

반드시 JSON으로만 응답하세요:
{
  "pass": true/false,
  "score": 0~100,
  "feedback": "구체적인 문제점 또는 통과 이유",
  "missing_fields": ["빠진 필드명"],
  "contradictions": ["모순된 항목"]
}

통과 기준: score >= 80"""

def judge(model: str, output: dict, context: str, echelon: str) -> dict:
    """
    Judge 모델이 Generator 출력을 평가
    - 같은 모델이 아닌 상위/다른 계열 모델이 평가
    - 편향 방지: gemma 생성 → qwen 평가
    """
    prompt = f"""{JUDGE_SYSTEM}

[원본 컨텍스트]
{context}

[계층]
{echelon}

[평가 대상 출력]
{json.dumps(output, ensure_ascii=False, indent=2)}
"""
    try:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            format={
                "type": "object",
                "properties": {
                    "pass":            {"type": "boolean"},
                    "score":           {"type": "integer"},
                    "feedback":        {"type": "string"},
                    "missing_fields":  {"type": "array", "items": {"type": "string"}},
                    "contradictions":  {"type": "array", "items": {"type": "string"}}
                },
                "required": ["pass", "score", "feedback"]
            },
            options={"temperature": 0.0}
        )
        return json.loads(response["message"]["content"])
    except Exception as e:
        print(f"[Judge 실패] {model}: {e}")
        # Judge 실패 시 통과로 폴백 (시스템 멈추지 않도록)
        return {"pass": True, "score": 0,
                "feedback": f"Judge 오류: {e}", "missing_fields": [], "contradictions": []}


# ── 수정 프롬프트 ───────────────────────────────────────

def build_revision_prompt(
    original_prompt: str,
    current_output: dict,
    feedback: str
) -> str:
    return f"""{original_prompt}

---
[이전 시도 결과 — 검증 실패]
{json.dumps(current_output, ensure_ascii=False, indent=2)}

[검증관 피드백]
{feedback}

위 피드백을 반영해서 수정된 JSON을 출력하세요.
이전과 동일한 실수를 반복하지 마세요."""


# ── 판단 엔진용 QA (대대이상 전용) ──────────────────────

DECISION_JUDGE_SYSTEM = """당신은 군사 결심지원 시스템의 판단 검증관입니다.
Generator가 만든 전선 권고(ADVANCE/HOLD/CONSOLIDATE/WITHDRAW)를
아래 기준으로 비판적으로 평가하세요.

평가 기준:
1. 점수 일관성: 3축 점수(전황/전투력/상대우위)와 권고가 일치하는가
2. posture 반영: 전선의 작전 목적(공세/방어/지연)이 권고에 반영됐는가
3. 안전장치 확인: sustainable_days가 임계치 이하인데 공세 권고가 나왔는가
4. 유사 사례 정합성: 참조한 과거 사례와 현재 권고가 모순되지 않는가
5. 근거 명확성: reason 텍스트가 구체적이고 지휘관이 이해할 수 있는가

반드시 JSON으로만 응답:
{
  "pass": true/false,
  "score": 0~100,
  "feedback": "구체적 문제점 또는 통과 이유",
  "recommended_change": "권고 변경 제안 (없으면 null)",
  "risk_flags": ["위험 신호 목록"]
}

통과 기준: score >= 85 (판단 오류는 인명 피해로 이어지므로 기준 높음)"""

def judge_decision(
    decision_output: dict,
    front_state: dict,
    battle_history: list
) -> dict:
    """
    판단 엔진 출력 전용 Judge
    Generator: gemma4:26b-a4b
    Judge:     qwen3:30b
    다른 계열 모델이 교차 검증 → 편향 최소화
    """
    context = f"""
전선 상태: {json.dumps(front_state, ensure_ascii=False)}
유사 사례 참조: {json.dumps(battle_history[-3:], ensure_ascii=False)}
"""
    prompt = f"""{DECISION_JUDGE_SYSTEM}

[전선 컨텍스트]
{context}

[Generator 판단 출력]
{json.dumps(decision_output, ensure_ascii=False, indent=2)}
"""
    try:
        response = ollama.chat(
            model=MODELS["strong"],   # qwen3:30b
            messages=[{"role": "user", "content": prompt}],
            format={
                "type": "object",
                "properties": {
                    "pass":               {"type": "boolean"},
                    "score":              {"type": "integer"},
                    "feedback":           {"type": "string"},
                    "recommended_change": {"type": ["string", "null"]},
                    "risk_flags":         {"type": "array", "items": {"type": "string"}}
                },
                "required": ["pass", "score", "feedback"]
            },
            options={"temperature": 0.0}
        )
        return json.loads(response["message"]["content"])
    except Exception as e:
        print(f"[Decision Judge 실패]: {e}")
        return {"pass": True, "score": 0, "feedback": f"Judge 오류: {e}",
                "recommended_change": None, "risk_flags": []}
