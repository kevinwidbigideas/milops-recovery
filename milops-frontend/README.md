# MilOps-Recovery 프론트엔드

Vite + React + Tailwind CSS

## 로컬 실행

```bash
npm install
cp .env.example .env
# .env에서 VITE_API_URL 확인 (기본: http://localhost:8000)
npm run dev
# → http://localhost:5173
```

## Vercel 배포

```bash
# Vercel CLI 설치
npm i -g vercel

# 배포
vercel

# 환경변수 설정 (Vercel 대시보드 또는 CLI)
vercel env add VITE_API_URL
# → 백엔드 ngrok URL 입력 (예: https://xxxx.ngrok.io)
```

## 백엔드 연결 (해커톤 현장)

로컬 FastAPI를 외부에서 접근 가능하게 하려면 ngrok 사용:

```bash
# ngrok 설치 후
ngrok http 8000
# → https://xxxx.ngrok.io 를 VITE_API_URL에 설정
```

## FastAPI CORS 설정 (백엔드 api/main.py에 추가)

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 해커톤용 전체 허용
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 화면 구성

```
┌─ Header ──────────────────────────────────────────────┐
│  LIVE  MilOps-Recovery  [전선A 권고] [전선B 권고]  시각 │
├─ 좌(3) ──┬─ 중앙(5) ─────────────────┬─ 우(4) ──────┤
│ 보고 입력 │ FrontPanel A  FrontPanel B │ 후송 큐      │
│ 데모 버튼 ├───────────────────────────┤              │
│ 활동 로그 │ UnitGrid                  │ 보급 보드    │
└───────────┴───────────────────────────┴──────────────┘
```
