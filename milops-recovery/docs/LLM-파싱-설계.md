---
type: design
layer: Kinetic
project: MilOps-Recovery
---

# LLM 파싱 설계

SituationReport.raw_text(비정형 보고)를 온톨로지 스키마의 JSON으로 변환하는 Kinetic Layer 설계.

---

## 1. 파이프라인 전체 흐름

```
[입력]
  데모: 텍스트 직접 입력
  실제: 음성(Whisper 로컬) → 텍스트 변환 후 동일 파이프라인

      ↓

[1단계] 부대 식별 (앵커링)
  부대 암호 → unit_id 확정
  온톨로지 그래프에서 해당 unit 노드 + 연결 객체 로드

      ↓

[2단계] report_type 분류
  정기 / 긴급 / 전투완료

      ↓

[3단계] LLM 파싱
  report_type별로 다른 모델/프롬프트 전략 적용
  출력: 계층별 권한에 맞는 JSON

      ↓

[4단계] QA (정기 보고만)
  별도 로컬 모델로 파싱 결과 검증
  정확도 확인 후 상위 부대로 전송

      ↓

[5단계] 온톨로지 그래프 갱신 (write)
  해당 unit의 권한 범위 내 객체만 갱신
```

---

## 2. 부대 식별 (앵커링)

전장에서는 부대별 고유 암호명(callsign)을 사용. raw_text 최상단에 암호명이 명시되므로, 파싱 전 1차로 callsign → unit_id 매핑 테이블로 확정.

```python
CALLSIGN_MAP = {
    "알파-1": "C1-P1-S1",   # 1중대 1소대 1분대
    "브라보-2": "C1-P1-S2",  # 1중대 1소대 2분대
    "찰리-3": "C1-P2-S1",   # 1중대 2소대 1분대
    # ...
}

def identify_unit(raw_text) -> str:
    # 첫 줄 또는 헤더에서 callsign 추출
    # 매핑 테이블에서 unit_id 반환
    # 매핑 실패 시 LLM으로 fallback 파싱
```

unit_id가 확정되면 온톨로지 그래프에서 해당 노드와 연결된 객체만 컨텍스트로 로드. 다른 부대 정보는 파싱 컨텍스트에 포함되지 않음.

---

## 3. 계층별 접근 권한 (Write 권한)

"각 계층은 자신의 권한 범위 내 객체만 갱신할 수 있다."

### 분대/소대급 (최하위)
**할 수 있는 것**: 현재 상황 보고 + 지원 요청

| 갱신 가능 객체 | 갱신 가능 필드 |
|---|---|
| Personnel | status (가용/부상/결원) |
| Resource | quantity_remaining_pct |
| Casualty | 신규 생성, triage, injury_description |
| SituationReport | raw_text 제출 |

**할 수 없는 것**: Front 상태 갱신, Mission 달성도 변경, ReplenishmentBoard 조작

### 중대/대대급 (중간)
**할 수 있는 것**: 예하 부대 보고 취합 + 후송/보급 필요 정리 + 상위 부대로 전달

| 갱신 가능 객체 | 갱신 가능 필드 |
|---|---|
| 위 분대/소대 항목 전체 포함 | |
| Unit | status, combat_effectiveness |
| Mission | 달성도 (진행중/달성완료/포기) |
| Casualty | 후송순위, 적합한 의료시설 순위 |
| EvacUnit | 가용도, 로스터 갱신 |
| Resource | 보급 물자 우선순위 |

**할 수 없는 것**: Front 전략적 중요도 변경, ReplenishmentBoard 우선순위 직접 조작, SupplyConvoy 출동 명령

### 대대 이상 (상위)
**할 수 있는 것**: 전체 전황 종합 판단 + 전략적 결정

| 갱신 가능 객체 | 갱신 가능 필드 |
|---|---|
| 위 중대/대대 항목 전체 포함 | |
| Front | 상태, 전략적 중요도, 상대적 우위 |
| Battle | 신규 생성, 적군 추정 피해, 신뢰도 |
| ReplenishmentBoard | 우선순위 가중치 조정 |
| SupplyConvoy | 출동 명령 |
| Unit | 철수/지속 권고 (status=Withdrawn) |

---

## 4. report_type별 파싱 전략

### 정기 보고 (1시간 틱)

```
목표: 정확도 최우선
모델: gemma4:e2b (thinking mode ON)
QA: 별도 경량 모델로 파싱 결과 검증 후 상위 부대 전송

파싱 깊이:
  Personnel 전체 상태
  Resource 전체 현황
  Casualty 신규/갱신
  Unit 종합 상태 평가
  Mission 진행도

프롬프트 전략:
  온톨로지 스키마 전체 컨텍스트 제공
  "빠짐없이 모든 필드를 채워라, 불확실하면 null"
  JSON만 출력, 다른 텍스트 없음

QA 프롬프트:
  "아래 JSON이 보고 내용과 일치하는지 확인하라.
   불일치 항목을 지적하고 수정안을 제시하라."
```

### 긴급 보고 (즉시 push)

```
목표: 속도 최우선, 핵심만
모델: gemma4:e2b (thinking mode OFF, 최단 응답)
QA: 없음, 즉시 전송

파싱 깊이:
  Casualty (위급/중상 위주)
  Unit.status (Critical 여부)
  Resource (임계치 미만 항목만)

프롬프트 전략:
  스키마 컨텍스트 최소화 (Casualty/Unit만)
  "핵심 수치만 추출, 3초 안에"
  불확실한 항목은 과감히 null 처리

출력 예시:
  {
    "report_type": "긴급",
    "unit_id": "C1-P3-S1",
    "casualties": [
      { "triage": "위급", "count": 1 },
      { "triage": "중상", "count": 2 }
    ],
    "unit_status": "Critical",
    "critical_resource": { "type": "탄약", "remaining_pct": 15 }
  }
```

### 전투완료 보고 (즉시 push → 추가 업데이트)

```
목표: 2단계 분리 처리

1단계 (즉시 push, 속도 우선):
  아군 피해 확정값 갱신
  - Personnel 상태 최종 확정
  - Casualty 후송 우선순위 즉시 업데이트
  - Resource 소모량 확정
  - Battle.status = 완료

2단계 (여유롭게, 정확도 우선):
  Mission 달성도 평가
  적군 추정 피해 + 신뢰도 입력 (지휘관 human-in-loop)
  Front 상대적 우위 갱신
  다음 작전 준비 상태 평가

프롬프트 전략 (1단계):
  "아군 피해와 물자 소모 확정값만 추출"

프롬프트 전략 (2단계):
  "Mission 달성도와 적군 상황을 지휘관 판단 기반으로 입력"
  enemy_confidence 필드 반드시 포함
  (확실 / 불확실)
```

---

## 5. 시스템 프롬프트 템플릿

```
[System]
당신은 군사 작전 보고를 구조화된 데이터로 변환하는 파서입니다.

규칙:
1. 아래 온톨로지 스키마에 정의된 객체와 필드만 사용할 것
2. 이 보고 부대의 권한 범위({echelon})를 벗어난 필드는 출력하지 말 것
3. 확실하지 않은 값은 null로 둘 것
4. JSON만 출력할 것, 다른 텍스트 절대 포함 금지
5. 스키마에 없는 필드를 추가하지 말 것

[권한 범위]
echelon: {분대 | 소대 | 중대 | 대대 이상}
갱신 가능 객체: {해당 계층의 접근 가능 객체 목록}

[온톨로지 스키마]
{해당 계층 권한 내 객체 스키마만 주입}

[User]
report_type: {정기 | 긴급 | 전투완료}
unit_id: {callsign → 매핑된 unit_id}
timestamp: {보고 시각}
보고 내용: {raw_text}
```

---

## 6. 구현 코드 구조 (Python + Ollama)

```python
import ollama
import json

CALLSIGN_MAP = { ... }  # 부대 암호 → unit_id 매핑

ECHELON_SCHEMA = {
    "분대": ["Personnel", "Resource", "Casualty", "SituationReport"],
    "소대": ["Personnel", "Resource", "Casualty", "SituationReport"],
    "중대": ["Personnel", "Resource", "Casualty", "Unit", 
             "Mission", "EvacUnit"],
    "대대이상": ["Personnel", "Resource", "Casualty", "Unit",
                "Mission", "EvacUnit", "Front", "Battle",
                "ReplenishmentBoard", "SupplyConvoy"],
}

def parse_sitrep(raw_text: str, report_type: str) -> dict:

    # 1단계: 부대 식별
    unit_id = identify_unit(raw_text)
    echelon = get_echelon(unit_id)

    # 2단계: 현재 상태 로드 (컨텍스트)
    current_state = load_unit_context(unit_id)

    # 3단계: report_type별 모델 설정
    think = report_type == "정기"  # 정기만 thinking mode
    
    # 4단계: 프롬프트 구성
    prompt = build_prompt(
        raw_text=raw_text,
        report_type=report_type,
        echelon=echelon,
        schema=ECHELON_SCHEMA[echelon],
        current_state=current_state
    )

    # 5단계: Ollama 호출
    response = ollama.chat(
        model="gemma4:e2b",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0.1}  # 파싱은 낮은 temperature
    )

    # 6단계: JSON 파싱
    parsed = json.loads(response["message"]["content"])

    # 7단계: QA (정기 보고만)
    if report_type == "정기":
        parsed = qa_check(parsed, raw_text)

    # 8단계: 온톨로지 그래프 갱신
    update_graph(parsed, echelon)

    return parsed


def qa_check(parsed: dict, raw_text: str) -> dict:
    qa_prompt = f"""
    아래 보고 내용과 파싱 결과가 일치하는지 확인하라.
    불일치 항목을 수정해서 올바른 JSON만 반환하라.

    보고 내용: {raw_text}
    파싱 결과: {json.dumps(parsed, ensure_ascii=False)}
    """
    response = ollama.chat(
        model="gemma4:e2b",
        messages=[{"role": "user", "content": qa_prompt}],
        options={"temperature": 0.0}
    )
    return json.loads(response["message"]["content"])
```

---

## 7. 데모 시나리오 (텍스트 입력 예시)

해커톤 데모에서 미리 준비할 가상 보고문 3종.

**시나리오 A — 긴급 보고**
```
알파-1 → 상황 긴급
교전 중 무전병 포함 3명 부상. 위급 1, 중상 2.
탄약 15% 잔여. 지원 요청.
```

**시나리오 B — 전투완료 보고**
```
브라보-2 → 전투 완료
교전 종료. 아군 경상 1명. 탄약 40% 소모.
적 분대 규모 접촉, 사살 2명 추정 (불확실).
요충지 목표 지점 확보. 미션 달성.
```

**시나리오 C — 정기 보고**
```
찰리-3 → 정기 현황 보고
인원: 가용 8명, 경상 1명 (후송 불필요).
탄약 65%, 식량 70%, 유류 80% 잔여.
현재 소강 상태. 미션 진행 중 (달성도 60% 추정).
특이사항 없음.
```

---

## 비고

- temperature 0.1 이하로 유지: 파싱 태스크는 창의성보다 정확성이 중요
- JSON 파싱 실패 시 retry 1회, 그래도 실패 시 raw_text 그대로 저장 후 수동 검토 큐로 이동
- 전투완료 2단계(적군 정보)는 지휘관이 직접 UI에서 입력하는 human-in-loop 방식
