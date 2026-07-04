// src/api.js
// FastAPI 백엔드 연동

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) throw new Error(`API 오류: ${res.status}`)
  return res.json()
}

// 전황 보고 제출
export const submitSitrep = (raw_text, report_type, unit_id) =>
  request('/sitrep', {
    method: 'POST',
    body: JSON.stringify({ raw_text, report_type, unit_id }),
  })

// 판단 엔진 실행
export const runDecision = (front_id, mission_id) =>
  request('/decide', {
    method: 'POST',
    body: JSON.stringify({ front_id, mission_id }),
  })

// 후송 + 보급 실행
export const runExecution = (front_id, recommendation) =>
  request(`/execute?front_id=${front_id}&recommendation=${recommendation}`, {
    method: 'POST',
  })

// 데모 시나리오 실행
export const runScenario = (idx) =>
  request(`/demo/${idx}`, { method: 'POST' })

// 전체 상태 조회 (폴링용)
export const getStatus = () => request('/')
