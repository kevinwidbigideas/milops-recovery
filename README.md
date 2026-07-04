# MilOps-Recovery

**D4D Deploy for Defense Hackathon — T3 Track**  
Battle Network · C2 · Sustainment

전장 상황 보고(SituationReport)를 LLM으로 파싱해 온톨로지 그래프에 반영하고, 판단 엔진이 전선별 권고를 출력한다. 그 결과에 따라 부상자 후송 큐와 보급 우선순위가 자동으로 편성된다.

---

## 아키텍처

```
비정형 보고문 (한국어 자연어)
        │
        ▼
┌──────────────────┐
│  LLM 파서        │  Ollama (gemma4) + Generator/Judge QA 루프
│  llm/parser.py   │  계층별(분대/소대/중대/대대) 스키마 적용
└────────┬─────────┘
         │ SitrepParsed (Pydantic)
         ▼
┌──────────────────┐
│  온톨로지 그래프  │  networkx MultiDiGraph
│  core/graph.py   │  Unit · Personnel · Resource · Casualty
└────────┬─────────┘  Battle · Front · Mission · SupplyConvoy
         │
         ▼
┌──────────────────┐
│  판단 엔진        │  3축 점수 (미션달성·전투력·상대우위)
│  engine/         │  + CBR (유사 사례 검색)
│  decision.py     │  → ADVANCE / HOLD / CONSOLIDATE / WITHDRAW
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  실행 체계        │  후송 큐 (triage 우선순위 + ETA)
│  execution/      │  보급보드 (ReplenishmentBoard)
│  evacuation.py   │  수송 동선 최적화 (왕복 차량 활용)
│  supply.py       │
└──────────────────┘
```

---

## 폴더 구조

```
D4D/
├── milops-recovery/          # 백엔드 (Python + FastAPI)
│   ├── core/
│   │   ├── ontology.py       # 15개 객체 클래스 + Enum 정의
│   │   └── graph.py          # 그래프 CRUD + 재계산 함수
│   ├── llm/
│   │   ├── parser.py         # SituationReport 파싱 메인
│   │   ├── prompts.py        # 계층별 프롬프트 + 스키마
│   │   └── qa_loop.py        # Generator/Judge 교차 검증
│   ├── engine/
│   │   ├── decision.py       # Front/Unit 레벨 판단 + 점수 계산
│   │   └── cbr.py            # Case-Based Reasoning
│   ├── execution/
│   │   ├── evacuation.py     # 후송 큐 + 시설 배정
│   │   ├── supply.py         # 보급 우선순위 보드
│   │   └── roundtrip.py      # 왕복 동선 최적화
│   ├── data/
│   │   ├── mock_state.py     # 초기 온톨로지 상태 (부대/전선/시설)
│   │   ├── mock_history.py   # 과거 전투 히스토리 (CBR용)
│   │   └── scenarios.py      # 데모 시나리오 A/B/C
│   ├── api/
│   │   └── main.py           # FastAPI 엔드포인트
│   ├── docs/                 # 설계 문서
│   ├── requirements.txt
│   └── run.sh
│
└── milops-frontend/          # 프론트엔드 (Vite + React + Tailwind)
    └── src/
        ├── App.jsx
        ├── api.js
        └── components/
            ├── FrontPanel.jsx    # 전선 현황 + 판단 결과
            ├── SitrepInput.jsx   # 상황 보고 입력
            ├── EvacQueue.jsx     # 후송 큐 표시
            ├── SupplyBoard.jsx   # 보급 우선순위 보드
            └── UnitGrid.jsx      # 부대 현황 그리드
```

---

## 설치 및 실행

### 요구사항

- Python 3.11+
- [Ollama](https://ollama.com) 설치
- Node.js 18+

### 백엔드

```bash
# 1. Ollama 모델 다운로드
ollama pull gemma4:e4b

# 2. Python 패키지 설치
cd milops-recovery
pip install -r requirements.txt

# 3. 서버 실행
uvicorn api.main:app --host 127.0.0.1 --port 8000
# → http://localhost:8000
# → http://localhost:8000/docs  (API 문서)
```

### 프론트엔드

```bash
cd milops-frontend
npm install
npm run dev
# → http://localhost:5173
```

### 데모 시나리오 실행

```bash
# 시나리오 A — 긴급 보고 (매복 공격, KIA/WIA 발생)
curl -X POST http://localhost:8000/demo/0

# 시나리오 B — 전투 완료 (CAS 지원 후 거점 확보)
curl -X POST http://localhost:8000/demo/1

# 시나리오 C — 정기 보고 (탄약·유류 임계, 보급 요청)
curl -X POST http://localhost:8000/demo/2
```

---

## 주요 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/sitrep` | 상황 보고 파싱 + 그래프 갱신 |
| POST | `/decide` | 판단 엔진 실행 |
| POST | `/execute` | 후송 + 보급 실행 |
| POST | `/demo/{0\|1\|2}` | 전체 파이프라인 데모 |
| GET | `/` | 서버 상태 확인 |

---

## 기술 스택

| 구분 | 기술 |
|------|------|
| 온톨로지 그래프 | networkx MultiDiGraph |
| LLM | Ollama — gemma4:e4b (로컬, air-gap 준수) |
| LLM 검증 | Generator/Judge QA 루프 (교차 모델 검증) |
| 백엔드 | FastAPI + uvicorn |
| 프론트엔드 | Vite + React + Tailwind CSS |
| 구조화 출력 | Pydantic v2 |
| CBR | scikit-learn (코사인 유사도) |
