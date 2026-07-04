#!/bin/bash
# MilOps-Recovery 실행 스크립트

echo "=== MilOps-Recovery 시작 ==="

# Ollama 모델 확인
echo "[1/3] Ollama 모델 확인..."
ollama list | grep gemma4 || ollama pull gemma4:e2b

# FastAPI 백그라운드 실행
echo "[2/3] FastAPI 서버 시작 (port 8000)..."
uvicorn api.main:app --reload --port 8000 &
API_PID=$!

# 잠깐 대기
sleep 2

# Streamlit 대시보드 실행
echo "[3/3] 대시보드 시작 (port 8501)..."
streamlit run ui/dashboard.py --server.port 8501 &
UI_PID=$!

echo ""
echo "✅ 실행 완료"
echo "   API:       http://localhost:8000"
echo "   API 문서:  http://localhost:8000/docs"
echo "   대시보드:  http://localhost:8501"
echo ""
echo "종료하려면 Ctrl+C"

wait $API_PID $UI_PID
