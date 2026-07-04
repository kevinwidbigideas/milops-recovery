# MilOps-Recovery

군사 작전 결심지원 시스템 — 온톨로지 기반 전장 현황 관리 + 판단 엔진 + 후송/보급 최적화

## 프로젝트 구조

```
milops-recovery/
├── core/               # 온톨로지 객체 정의 (Semantic Layer)
│   ├── ontology.py     # 전체 객체 클래스 + networkx 그래프
│   └── graph.py        # 그래프 CRUD 함수
│
├── llm/                # LLM 파싱 (Kinetic Layer)
│   ├── parser.py       # SituationReport → JSON
│   ├── prompts.py      # 프롬프트 템플릿
│   └── qa.py           # QA 검증
│
├── engine/             # 판단 엔진 (Dynamic Layer)
│   ├── decision.py     # Front/Unit 레벨 판단
│   ├── scoring.py      # 3축 점수 계산
│   └── cbr.py          # Case-Based Reasoning (유사 사례)
│
├── execution/          # 실행 체계 (Kinetic + Dynamic)
│   ├── evacuation.py   # 후송 큐 + EvacUnit 배정 + 시설 매칭
│   ├── supply.py       # ReplenishmentBoard + SupplyConvoy
│   └── roundtrip.py    # 왕복 동선 최적화
│
├── data/               # 가상 데이터셋
│   ├── mock_state.py   # 초기 온톨로지 인스턴스 (부대/전선/시설)
│   ├── mock_history.py # 과거 Battle 히스토리 (10개)
│   └── scenarios.py    # 데모 시나리오 A/B/C
│
├── api/                # FastAPI 서버
│   └── main.py         # 엔드포인트
│
├── ui/                 # 대시보드 (Streamlit)
│   └── dashboard.py
│
├── requirements.txt
└── run.sh              # 한 번에 실행
```

## 설치 및 실행

```bash
# 1. 패키지 설치
pip install -r requirements.txt

# 2. Ollama 설치 후 모델 다운로드
ollama pull gemma4:e2b

# 3. 실행
bash run.sh
# → FastAPI: http://localhost:8000
# → Dashboard: http://localhost:8501
```

## 기술 스택

```
온톨로지 그래프: networkx
LLM 파싱:       Ollama (gemma4:e2b)
판단 엔진:       Python (scipy, scikit-learn, numpy)
API 서버:        FastAPI
대시보드:        Streamlit
경로 최적화:     networkx (최단 경로)
```
