# MilOps-Recovery — 프로젝트 마스터 문서
> Claude Code 작업 기준 문서. 이 파일을 읽고 작업을 시작할 것.

---

## 폴더 구조

```
D4D/
├── MILOPS_MASTER.md          ← 지금 이 파일
├── milops-recovery/          ← 백엔드 (Python + FastAPI)
│   ├── core/                 온톨로지 클래스 + networkx 그래프
│   ├── llm/                  LLM 파서 + QA 루프
│   │   ├── parser.py         Pydantic structured output 기반 파서
│   │   ├── prompts.py        계층별 프롬프트 템플릿
│   │   └── qa_loop.py        Generator/Judge 교차 검증 루프
│   ├── engine/               판단 엔진 + CBR (유사 사례)
│   ├── execution/            후송 + 보급 실행 체계
│   ├── data/                 가상 데이터 + 데모 시나리오
│   ├── api/                  FastAPI 서버 (port 8000)
│   ├── docs/                 설계 문서 (온톨로지 마크다운)
│   │   ├── 00-온톨로지-개요.md
│   │   ├── LLM-파싱-설계.md
│   │   ├── 판단엔진-알고리즘-설계.md
│   │   ├── 후송-보급-실행체계-설계.md
│   │   └── Objects/          (15개 객체 노트)
│   ├── requirements.txt
│   └── run.sh
└── milops-frontend/          ← 프론트엔드 (Vite + React + Tailwind)
    ├── src/
    │   ├── App.jsx
    │   ├── api.js
    │   └── components/
    │       ├── Header.jsx
    │       ├── FrontPanel.jsx
    │       ├── SitrepInput.jsx
    │       ├── EvacQueue.jsx
    │       ├── SupplyBoard.jsx
    │       └── UnitGrid.jsx
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    ├── vercel.json
    └── .env.example
```

---

## 프로젝트 개요

**프로젝트명**: MilOps-Recovery
**해커톤**: D4D Deploy for Defense — T3 트랙 (Battle Network, C2, Sustainment)
**핵심 개념**: 온톨로지 기반 전장 결심지원 시스템

### 무엇을 만드는가

전장에서 발생하는 비정형 상황 보고(SituationReport)를 LLM으로 파싱해 온톨로지 그래프에 반영하고, 판단 엔진이 전선별 권고(ADVANCE/HOLD/CONSOLIDATE/WITHDRAW)를 출력한다. 그 결과에 따라 부상자 후송 큐와 보급 우선순위가 자동으로 구성되며, 수송 동선을 최적화한다.

### 왜 온톨로지인가

팔란티어 Foundry/Gotham의 핵심 철학이 ontology-first 데이터 모델링이다. 이 프로젝트는 그 구조를 군사 도메인에 직접 재현한다. 심사위원(팔란티어 파트너)들이 바로 알아볼 수 있는 구조다.

### 3개 레이어 (팔란티어 아키텍처 용어)

```
Semantic Layer  — 온톨로지 스키마 (객체 + 관계 정의)         ✅ 완성
Kinetic Layer   — LLM 파싱 + AI-driven Action               🔧 구현 필요
Dynamic Layer   — 판단 알고리즘 + 시뮬레이션 + 자기개선      🔧 구현 필요
```

---

## 온톨로지 핵심 구조

### 15개 객체

| 레이어 | 객체 | 핵심 역할 |
|---|---|---|
| 진영 | Enemy, Friendly | 적/아군 최상위 분류 |
| 국가 | Nation | 군사력 수치, 참전 상태 |
| 부대 | Unit | 대대~분대, 의사결정권자 |
| 부대 하위 | Personnel | 구성원, 보직(role), 결원 여부 |
| 부대 하위 | Resource | 식량/무기/탄약, 보급 우선순위 |
| 부대 하위 | Casualty | 부상자, Triage, 후송 순위 |
| 지원 | EvacUnit | 후송 전담 (전선→후방) |
| 지원 | SupplyConvoy | 보급 전담 (후방→전선) |
| 지원 | MedicalFacility | 의료시설 |
| 전장 | Front | 전선 (posture, 전략적 중요도) |
| 전장 | Battle | 전투 (피해, 적군 추정, 신뢰도) |
| 전장 | Mission | 임무 (달성도, 중요도) |
| 산출물 | ReplenishmentBoard | 결원+물자부족 통합 우선순위 뷰 |
| 트리거 | SituationReport | 전체 시스템의 쓰기 트리거 |

### 핵심 순환 구조 (8단계 사이클)

```
0. SituationReport 발생 (1시간 틱 / 긴급 즉시push / 전투완료 즉시push)
1. Battle 발생 → Unit의 Personnel/Resource/Casualty 상태 갱신
2. Battle 누적 → Front 상태·상대적 우위 갱신
3. 중앙 결심지원 엔진이 Front + Mission 상태를 읽음
4. 엔진 출력 → Resource 보급 우선순위, Unit 철수/지속 권고
5. 결원 발생 → 전선 내부 캐스케이드 (같은 상위 Unit → 같은 Mission 공유 부대)
6. 캐스케이드 미해소 → ReplenishmentBoard → 후방 예비대 투입 전략적 결정
7. ReplenishmentBoard 우선순위 → SupplyConvoy 출동 (전투중 Front 우회)
8. 다음 SituationReport → 0으로 돌아감
```

### Unit 계층 구현 범위

```
대대 → 중대 → 소대 → 분대  (스키마에 전부 정의)
실제 재귀 집계 로직은 소대-분대 2단계만 구현
대대-중대는 스키마에만 존재 → 피칭에서 확장성 근거로 사용
```

---

## LLM 모델 구성 (계층별)

### 에어갭 + 소버린 AI 원칙

군사 데이터는 외부 API로 나가면 안 됨. 모든 모델은 Ollama 로컬 실행.
GLM-5.2는 성능은 뛰어나지만 로컬 실행 시 256GB RAM 필요 → 에어갭 불가 → 제외.

### 계층별 모델

```
분대/소대 (전방, 저전력)
  Generator: gemma4:e4b   (~3GB RAM)
  Judge:     없음 (속도 최우선, QA 생략)
  용도:      긴급 보고 파싱, Casualty/Resource 즉시 갱신

중대/대대 (중간 지휘소)
  Generator: gemma4:e4b   (빠른 파싱)
  Judge:     gemma4:26b-a4b  (~16GB RAM, 한 단계 위 모델 검증)
  용도:      정기 보고 종합, Mission/Unit 갱신

대대 이상 (후방 지휘소)
  Generator: gemma4:26b-a4b  (판단 초안)
  Judge:     qwen3:30b       (~19GB RAM, 다른 계열로 교차 검증)
  용도:      판단 엔진 종합, Front/Battle/시뮬레이션

※ 긴급 보고는 계층 무관하게 Judge 생략 (속도 우선)
※ 데모는 gemma4:e4b 단일 모델로 시연, 피칭에서 계층 구조 설명
```

### Ollama 모델 설치

```bash
ollama pull gemma4:e4b        # 필수 (데모용)
ollama pull gemma4:26b-a4b    # 중대/대대 Judge용 (여유 있으면)
ollama pull qwen3:30b         # 대대이상 Judge용 (여유 있으면)
```

---

## LLM 파싱 (Kinetic Layer)

### 스택

```
파싱 방식: Pydantic structured output (Ollama format= 파라미터)
          json.loads 후처리 방식 대신 스키마 강제로 파싱 실패율 최소화
데모 입력: 텍스트
실제 입력: Whisper(음성→텍스트) → 동일 파이프라인
```

### 파이프라인

```
raw_text 입력
  → 1단계: 부대 식별 (CALLSIGN_MAP으로 unit_id 확정)
  → 2단계: report_type 감지 (정기/긴급/전투완료)
  → 3단계: 계층별 권한(echelon)에 맞는 프롬프트 구성
  → 4단계: Generator 모델 호출 → Pydantic schema 강제 JSON
  → 5단계: Judge 모델 교차 검증 (계층·report_type에 따라 실행 여부 결정)
  → 6단계: 온톨로지 그래프 write
```

### QA 루프 (qa_loop.py)

```
같은 모델이 자기 출력을 평가하면 자기 편향(self-serving bias) 발생
→ Generator와 Judge를 다른 모델로 분리

분대/소대   e4b 생성 → Judge 없음
중대/대대   e4b 생성 → 26b-a4b 검증 → 실패 시 재생성 (최대 2회)
대대이상    26b-a4b 생성 → qwen3:30b 검증 (다른 계열 교차 검증)
            Judge가 권고 변경 제안 시 자동 반영 + original_recommendation 기록

판단 엔진 Judge 기준: score >= 85 (파싱 Judge 80보다 엄격, 판단 오류 = 인명 피해)
```

### report_type별 전략

```
정기     thinking mode ON, 전체 필드 파싱, Judge 검증 후 상위 전달
긴급     thinking mode OFF, Casualty + Unit.status 위주, 즉시 전달 (Judge 생략)
전투완료  2단계: 아군 피해 즉시push → 적군/미션 정보 여유롭게
```

### 계층별 write 권한

```
분대/소대   Personnel, Resource, Casualty 갱신만
중대/대대   + Unit.status, Mission.달성도, EvacUnit
대대이상    + Front, Battle, ReplenishmentBoard, SupplyConvoy
```

---

## 판단 엔진 (Dynamic Layer)

### 입력 3축

```
전황점수    = Mission.completion_rate × Mission.중요도 가중치
부대상태점수 = (가용인원비율 × 0.6 + 평균물자잔량 × 0.4) × 100 - sustainable_days 페널티
상대우위점수 = Front.relative_advantage × 적정보 신뢰도 가중치
             (확실=1.0, 불확실=0.6)
```

### posture별 가중치 및 임계치

```python
POSTURE_WEIGHTS = {
    "Offensive": { "w_mission": 0.50, "w_force": 0.30, "w_advantage": 0.20,
                   "thresholds": {"ADVANCE": 70, "HOLD": 50, "CONSOLIDATE": 30} },
    "Defensive": { "w_mission": 0.20, "w_force": 0.40, "w_advantage": 0.40,
                   "thresholds": {"HOLD": 60, "CONSOLIDATE": 40} },
    "Delay":     { "w_mission": 0.10, "w_force": 0.50, "w_advantage": 0.40,
                   "thresholds": {"HOLD": 40} },
    "Withdrawal":{ "w_mission": 0.10, "w_force": 0.60, "w_advantage": 0.30,
                   "thresholds": {} },
}
```

### 3가지 학습 방식

```
방식 1: 가중치 자동 보정    과거 Battle 데이터 10개 이상 → 상관관계로 가중치 재계산
방식 2: 임계치 자동 도출    성공 케이스 하위 20% 점수를 안전 임계치로 설정
방식 3: 유사 사례 참조 (CBR) 현재 상태 벡터와 과거 Battle 코사인 유사도 계산 → top 3 제시
        데이터 10개 미만이면 수동 설정값 폴백 (데모 안정성 보장)
```

### sustainable_days override (안전장치)

```python
if sustainable_days < 2:                    → 무조건 WITHDRAW
elif sustainable_days < 5 and total < 60:   → 무조건 CONSOLIDATE
```

### 출력 형태

```json
{
  "recommendation": "CONSOLIDATE",
  "reason": "전투력 42% / 탄약 32% 임계치 이하 / 지속가능일 4일",
  "scores": { "mission": 40.0, "force": 38.3, "advantage": 60.0, "total": 44.1 },
  "similar_cases": [
    { "similarity": 91.2, "date": "2024-04-02", "decision_made": "CONSOLIDATE",
      "outcome": "성공", "mission_achieved": true, "loss_rate": 0.12 }
  ],
  "confidence": "높음",
  "qa": {
    "passed": true,
    "score": 91,
    "generator": "gemma4:26b-a4b",
    "judge": "qwen3:30b",
    "recommended_change": null
  }
}
```

---

## 후송 실행 체계

### Casualty 큐 정렬

```python
# 복합키: (Triage 등급, 대기시간)
# 같은 등급 내에서는 먼저 다친 사람이 우선 (무한 밀림 방지)
TRIAGE_PRIORITY = {"위급": 0, "중상": 1, "경상": 2, "정신적": 3}
```

### 판단 결과별 큐 구성

```
ADVANCE     위급/중상만 즉시 후송, 경상은 현장 처치
HOLD        전원 순차 후송
CONSOLIDATE 전원 순차 후송
WITHDRAW    위급 즉시, 나머지는 철수와 동시 이동
```

### MedicalFacility 매칭

```
1단계 필터: 조치 가능한 부상 정도/내용 + 병상 가용 여부
2단계 랭킹: 이송시간(50%) + 가용도(30%) + 전문성(20%)
3단계 예외: 정신적 부상 → requires_human_review=True, 군의관 승인 필요
```

---

## 보급 실행 체계

### ReplenishmentBoard 우선순위 점수

```python
score = Front.전략적중요도 × 8      # 0~40
      + Mission.중요도 × 8          # 0~40
      + (1 - Unit.전투력) × 20      # 0~20
      + urgency_bonus               # 30(3일미만) / 15(7일미만) / 0
      + recommendation_bonus        # CONSOLIDATE:20 / HOLD:10 / ADVANCE:5
```

### 결원 캐스케이드 (전선 내부 임시 보충)

```
1차: 같은 상위 Unit 내 형제 부대에서 같은 role 탐색
2차: 같은 Mission 공유 부대에서 같은 role 탐색
→ 둘 다 실패 시 ReplenishmentBoard로 이관 → 후방 예비대 투입 전략적 결정
※ 캐스케이드는 임시방편 (총 전투력 불변), 후방 예비대는 별도 전략적 결정
```

### 왕복 동선 최적화

```
EvacUnit 복귀 시 (is_returning=True):
  → ReplenishmentBoard 상위 항목 확인
  → 경로상 보급 거점 들러 보급+충원인력 적재
  → 같은 차량으로 전선 복귀 → 별도 SupplyConvoy 출동 절약
```

---

## 데모 시나리오

### 두 전선 구성

```
전선A (FRONT-A): 북부 전선, Offensive (공세)
전선B (FRONT-B): 중부 전선, Defensive (방어)
```

### 시나리오 흐름 (7단계)

```
A-T1  전선A 긴급 → 1분대 무전병 위급 + 탄약 15% → 후송 큐 즉각 구성
B-T1  전선B 정기 → 소강 상태 안정 → HOLD
A-T2  전선A 전투완료 → CONSOLIDATE (유사사례 B-004/006/007, 유사도 87~91%)
B-T2  전선B 긴급 → 소대장 중상, 캐스케이드 트리거
[통합] 두 전선 동시 비교: A(CONSOLIDATE 41.2점) vs B(HOLD 54.8점)
A-T3  전선A 정기 → 보급 완료 후 재판단 → ADVANCE (회복 확인)
B-T3  전선B 전투완료 → EVAC-02 복귀편 탄약+충원병 적재 (왕복 최적화)
```

### 가상 초기 데이터

```
과거 Battle 히스토리: 10개 (data/mock_history.py)
초기 부대 상태: 1중대 3소대 6분대 (data/mock_state.py)
  - 1분대: 무전병 결원, 탄약 위기
  - 4분대: 탄약수 결원, 탄약 심각
  - 5분대: 탄약/유류 부족
```

---

## 당일 해야 할 일 (우선순위 순)

### 필수 (데모 작동에 직결)

```
1. 환경 셋업
   cd milops-recovery
   pip install -r requirements.txt
   ollama pull gemma4:e4b        ← e2b 아님, e4b

2. __init__.py 추가 (Python 패키지 인식)
   touch core/__init__.py llm/__init__.py engine/__init__.py
   touch execution/__init__.py data/__init__.py api/__init__.py

3. FastAPI CORS 추가 (api/main.py 상단에 삽입)
   from fastapi.middleware.cors import CORSMiddleware
   app.add_middleware(CORSMiddleware, allow_origins=["*"],
                      allow_methods=["*"], allow_headers=["*"])

4. 백엔드 실행 테스트
   uvicorn api.main:app --reload --port 8000
   http://localhost:8000/docs 에서 엔드포인트 확인

5. Ollama 파싱 테스트
   POST /sitrep 에 시나리오 A-T1 raw_text 넣어서 JSON 확인
   실패 시 llm/prompts.py 수정 (Pydantic schema 방식이므로 format= 파라미터 확인)

6. 프론트엔드 실행
   cd milops-frontend
   npm install
   cp .env.example .env
   npm run dev → http://localhost:5173

7. 데모 버튼 연결 확인
   A-T1 버튼 클릭 → FrontPanel에 결과 뜨는지 확인
```

### 중요 (완성도 향상)

```
8. end-to-end 테스트
   A-T1 → A-T2 → 통합 비교 화면까지 흐름 확인
   QA 루프 출력 (qa.passed, qa.feedback)이 응답에 포함되는지 확인

9. Vercel 배포
   ngrok http 8000 → URL 복사
   milops-frontend/.env 에 VITE_API_URL=ngrok URL 설정
   cd milops-frontend && vercel
   QR코드 생성 → 피칭 중 심사위원 접속용

10. 데모 리허설
    7단계 흐름 2~3회 반복
    각 단계 설명 멘트 정리
```

### 여유 있으면

```
11. Judge 모델 추가 설치 (하드웨어 여유 있으면)
    ollama pull gemma4:26b-a4b   # 중대/대대 Judge
    ollama pull qwen3:30b        # 대대이상 Judge
    → qa_loop.py의 MODELS 딕셔너리가 자동으로 활용

12. UI 디테일 보완
    FrontPanel에 qa.feedback 표시 영역 추가
    두 전선 비교 화면 임팩트 강화

13. 피칭 슬라이드 (3분 기준)
    문제 → 온톨로지 구조 → 3개 레이어 → 데모 → 확장성
```

---

## 피칭 핵심 포인트

### 팔란티어 파트너 심사위원에게 강조할 것

```
"이 시스템은 팔란티어 Foundry/Gotham의 Semantic-Kinetic-Dynamic
3레이어 구조를 군사 도메인에 직접 재현했습니다.
Semantic Layer에서 온톨로지를 먼저 단단히 잡고,
Kinetic Layer에서 LLM이 비정형 보고를 온톨로지에 write하며,
Dynamic Layer에서 룰+CBR+시뮬레이션으로 결심을 지원합니다."
```

### 1단계 심사 평가 항목 대응

```
문제 적합성 (25%):    T3 Battle Network + Sustainment + C2 직접 해당
군 적용 가능성 (30%): 계층별 보고 체계, 에어갭 환경, 소버린 AI 구조
기술 구현 (25%):      온톨로지 그래프 + LLM 파싱 + CBR + QA 루프
창의성 (20%):         왕복 동선 최적화, 캐스케이드 결원 보충, 교차 모델 검증
```

### 2단계 심사 평가 항목 대응

```
임팩트 및 확장성 (35%):  재난 대응, 물류 최적화로 민수 확장 가능
글로벌 확장 가능성 (25%): APAC 동맹국 군 체계 적용 가능
기술 난이도 (20%):       온톨로지 + LLM + CBR + Generator/Judge 교차 검증
팀 추진력 (20%):         혼자 24시간 내 풀스택 구현
```

---

## 기술 스택 요약

```
백엔드
  언어:      Python 3.11+
  서버:      FastAPI + uvicorn
  온톨로지:  networkx
  LLM:      Ollama 로컬 (에어갭 대응, 소버린 AI)
  모델:      gemma4:e4b (필수) / gemma4:26b-a4b / qwen3:30b (옵션)
  파싱:      Pydantic structured output (스키마 강제)
  QA:       Generator/Judge 교차 검증 (qa_loop.py)
  판단엔진:  scipy, scikit-learn, numpy

프론트엔드
  번들러:    Vite
  프레임워크: React 18
  스타일:    Tailwind CSS
  배포:      Vercel

배포 구조
  백엔드: 로컬 + ngrok 터널링
  프론트: Vercel (VITE_API_URL=ngrok URL)
```

---

## Claude Code 작업 시작 예시

```bash
# 환경 셋업부터
"milops-recovery에서 pip install, __init__.py 추가, CORS 미들웨어 넣고
 ollama pull gemma4:e4b 후 uvicorn 서버 실행해줘"

# 파싱 테스트
"llm/parser.py로 이 텍스트 파싱해봐:
 '알파-1 → 긴급상황. 무전병 위급 1명, 탄약 15% 잔여.'
 Pydantic UrgentParsed 스키마로 JSON이 제대로 나오는지 확인해줘"

# QA 루프 테스트
"llm/qa_loop.py의 run_with_qa 함수를 echelon=중대로 테스트해봐.
 gemma4:e4b가 생성하고 gemma4:26b-a4b가 검증하는 흐름이 작동하는지 확인해줘.
 26b 모델 없으면 e4b 단일로 폴백하게 MODELS 수정해줘"

# 프론트 연결
"milops-frontend npm install하고 dev 서버 켜줘.
 A-T1 버튼 클릭 시 /demo/0 호출하고 FrontPanel에 결과 + QA 피드백 뜨는지 확인해줘"

# 전체 흐름
"A-T1 → B-T1 → A-T2 → B-T2 순서로 데모 시나리오 실행해서
 두 전선 판단 패널이 동시에 업데이트되는지 확인해줘"
```

---

## 핵심 구현 구멍 — 당일 반드시 채워야 할 것

설계는 완성됐지만 코드에서 파이프라인이 끊긴 구간이 있음.
이 구간이 채워져야 "보고 → 전선 상황 변화 → 판단 → 후송/보급"이 실제로 연결됨.

### 끊긴 구간 (파이프라인 순서)

```
SituationReport 입력
    ↓
LLM 파싱 → Personnel/Resource/Casualty 갱신   ✅ 작동
    ↓
[구멍 1] Battle 객체 생성/갱신                ❌ 주석만 있고 미구현
    ↓
[구멍 2] Front.relative_advantage 재계산      ❌ 없음
         Unit.sustainable_days 재계산          ❌ 7.0 하드코딩
         Mission.completion_rate 갱신          ❌ 없음
    ↓
판단 엔진 실행                                 ⚠️ 하드코딩 값으로 돌아감
    ↓
[구멍 3] ReplenishmentBoard가 그래프 우회      ⚠️ 그래프 없이 직접 계산
    ↓
후송 큐 / SupplyConvoy 출동                    ✅ 로직은 있음
```

---

### 구멍 1 — Battle 갱신 (core/graph.py)

`apply_parsed_data` 함수 안에 `# Battle 처리 로직 (생략)` 주석이 있는 곳.
아래 함수를 graph.py에 추가하고 apply_parsed_data에서 호출할 것.

```python
def update_battle_from_parsed(parsed: dict, unit_id: str):
    """
    전투완료 보고에서 Battle 객체 생성 또는 갱신
    """
    b_data = parsed.get("battle_update")
    if not b_data:
        return

    battle_id = b_data.get("battle_id") or f"B-{unit_id}-{parsed['timestamp']}"
    existing = get_obj(f"battle:{battle_id}")

    if existing:
        # 기존 Battle 갱신
        existing.status = b_data.get("status", "완료")
        existing.enemy_casualties_estimated = b_data.get("enemy_casualties_estimated", 0)
        existing.enemy_confidence = Confidence(
            b_data.get("enemy_confidence", "불확실")
        )
        update_node(existing)
    else:
        # 신규 Battle 생성
        unit = get_unit(unit_id)
        front_id = getattr(unit, "front_id", "FRONT-A")
        mission_id = b_data.get("mission_id", "M001")

        battle = Battle(
            battle_id=battle_id,
            front_id=front_id,
            mission_id=mission_id,
            friendly_unit_ids=[unit_id],
            enemy_unit_ids=[],
            friendly_casualties=len(parsed.get("casualties", [])),
            friendly_resource_consumed=b_data.get("friendly_resource_consumed_pct", 0),
            enemy_casualties_estimated=b_data.get("enemy_casualties_estimated", 0),
            enemy_confidence=Confidence(b_data.get("enemy_confidence", "불확실")),
            occurred_at=parsed["timestamp"],
            status=b_data.get("status", "완료"),
        )
        add_node(battle)
        front = get_front(front_id)
        if front:
            add_edge(battle, front, "occurs_in")
        add_edge(unit, battle, "participates_in")

    # Battle 갱신 후 Front/Mission 상태 연쇄 갱신
    recalculate_front_state(front_id)
    recalculate_unit_sustainable_days(unit_id)
```

---

### 구멍 2 — Front/Unit/Mission 재계산 (core/graph.py)

Battle이 쌓일 때마다 Front 상태와 Unit 지속가능일을 갱신하는 함수.
graph.py 하단에 추가할 것.

```python
def recalculate_front_state(front_id: str):
    """
    해당 Front의 최근 Battle 결과로 relative_advantage 재계산
    아군 피해 vs 적군 추정 피해 비율로 단순 계산
    """
    front = get_front(front_id)
    if not front:
        return

    # Front에 연결된 모든 Battle 수집
    battles = [
        G.nodes[n]["data"]
        for n in G.predecessors(f"front:{front_id}")
        if G.nodes[n]["type"] == "Battle"
    ]
    if not battles:
        return

    # 최근 3개 Battle 기준
    recent = sorted(battles, key=lambda b: b.occurred_at, reverse=True)[:3]

    friendly_loss = sum(b.friendly_casualties for b in recent)
    enemy_loss    = sum(b.enemy_casualties_estimated for b in recent)
    total         = friendly_loss + enemy_loss

    if total > 0:
        # 적 손실이 많을수록 아군 우위
        front.relative_advantage = round(enemy_loss / total, 2)
    else:
        front.relative_advantage = 0.5

    # Front 상태 갱신
    units = get_front_units(front_id)
    avg_effectiveness = (
        sum(u.combat_effectiveness for u in units) / len(units)
        if units else 0.5
    )
    if avg_effectiveness < 0.3:
        front.status = FrontStatus.ENEMY
    elif avg_effectiveness < 0.5:
        front.status = FrontStatus.FIGHTING
    else:
        front.status = FrontStatus.FIGHTING

    update_node(front)


def recalculate_unit_sustainable_days(unit_id: str):
    """
    Personnel + Resource 실제 값으로 sustainable_days 재계산
    하드코딩된 7.0 대신 실제 데이터 기반
    """
    unit = get_unit(unit_id)
    if not unit:
        return

    resources = get_unit_resources(unit_id)
    avg_resource = (
        sum(r.quantity_pct for r in resources) / len(resources)
        if resources else 1.0
    )
    effectiveness = unit.combat_effectiveness

    # 인원 60% + 물자 40% → 최대 14일 기준
    days = round((effectiveness * 0.6 + avg_resource * 0.4) * 14, 1)
    unit._sustainable_days = days
    update_node(unit)


def recalculate_mission_completion(mission_id: str, battle_outcome: str):
    """
    전투 결과로 Mission 달성도 갱신
    battle_outcome: "성공"|"부분성공"|"실패"
    """
    mission_node = f"mission:{mission_id}"
    if mission_node not in G.nodes:
        return

    mission = G.nodes[mission_node]["data"]
    delta = {"성공": 0.2, "부분성공": 0.1, "실패": -0.05}.get(battle_outcome, 0)
    mission.completion_rate = round(
        max(0.0, min(1.0, mission.completion_rate + delta)), 2
    )
    update_node(mission)
```

---

### 구멍 3 — ReplenishmentBoard를 그래프 기반으로 (execution/supply.py)

현재 `build_replenishment_board`가 그래프를 거치지 않고 직접 계산함.
`get_vacancies`, `get_critical_resources`는 graph.py에 이미 있으니
아래처럼 그래프 쿼리로 교체할 것.

```python
# 기존 코드 (그래프 우회)
for unit in units:
    for vacancy in get_vacancies(unit.unit_id):   # ← 이미 graph.py 함수
    for resource in get_critical_resources(unit.unit_id):  # ← 이미 graph.py 함수

# 추가할 것: Front 전체 Unit을 그래프에서 직접 가져오기
from core.graph import get_front_units, G

def get_all_front_vacancies_and_resources(front_id: str):
    """
    Front 그래프 노드에서 직접 결원·물자부족 탐색
    ReplenishmentBoard의 핵심 — 그래프를 순회해서 한 번에 뽑아냄
    """
    units = get_front_units(front_id)
    result = {"vacancies": [], "critical_resources": []}

    for unit in units:
        for v in get_vacancies(unit.unit_id):
            result["vacancies"].append({
                "unit_id":   unit.unit_id,
                "unit_name": unit.name,
                "role":      v.role,
                "front_id":  front_id,
            })
        for r in get_critical_resources(unit.unit_id):
            result["critical_resources"].append({
                "unit_id":      unit.unit_id,
                "unit_name":    unit.name,
                "resource_type": r.type,
                "quantity_pct": round(r.quantity_pct * 100, 1),
                "front_id":     front_id,
            })

    return result
```

---

### 당일 Claude Code에게 줄 지시 순서

```
1. "core/graph.py에 update_battle_from_parsed, recalculate_front_state,
   recalculate_unit_sustainable_days, recalculate_mission_completion 함수 추가하고
   apply_parsed_data 함수 안의 Battle 주석 부분에 연결해줘"

2. "연결 후 시나리오 A-T2 (전투완료 보고)를 POST /sitrep 으로 실행해서
   Front.relative_advantage와 Unit._sustainable_days가 실제로 바뀌는지 확인해줘"

3. "execution/supply.py의 build_replenishment_board에
   get_all_front_vacancies_and_resources를 사용하도록 교체해줘"

4. "A-T1 → A-T2 → /decide 순서로 실행했을 때
   판단 엔진의 scores.force 값이 A-T1 이후 떨어지고
   A-T2 이후 Front.relative_advantage가 바뀌는지 확인해줘"
```
