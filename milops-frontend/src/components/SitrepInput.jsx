// src/components/SitrepInput.jsx
import { useState } from 'react'
import { submitSitrep, runScenario } from '../api'

const UNITS = [
  { id: 'C1-P1-S1', label: '알파-1 (1분대)' },
  { id: 'C1-P1-S2', label: '알파-2 (2분대)' },
  { id: 'C1-P2-S1', label: '브라보-1 (3분대)' },
  { id: 'C1-P2-S2', label: '브라보-2 (4분대)' },
  { id: 'C1-P3-S1', label: '찰리-1 (5분대)' },
  { id: 'C1-P3-S2', label: '찰리-2 (6분대)' },
]

const TYPES = ['정기', '긴급', '전투완료']

const DEMO_LABELS = [
  { idx: 0, label: 'A-T1', desc: 'RCIED 매복 긴급', color: 'border-danger text-danger' },
  { idx: 1, label: 'B-T1', desc: 'L자형 매복 완료', color: 'border-warning text-warning' },
  { idx: 2, label: 'A-T2', desc: '로켓 집중 포격', color: 'border-danger text-danger' },
  { idx: 3, label: 'B-T2', desc: '탄약·유류 임계', color: 'border-info text-info' },
  { idx: 4, label: 'A-T3', desc: '소대 진지 강습', color: 'border-danger text-danger' },
  { idx: 5, label: 'B-T3', desc: '복합 IED 완료', color: 'border-success text-success' },
]

export default function SitrepInput({ onResult }) {
  const [text, setText] = useState('')
  const [unit, setUnit] = useState('C1-P1-S1')
  const [type, setType] = useState('정기')
  const [loading, setLoading] = useState(false)
  const [demoLoading, setDemoLoading] = useState(null)

  async function handleSubmit() {
    if (!text.trim()) return
    setLoading(true)
    try {
      const result = await submitSitrep(text, type, unit)
      onResult(result)
      setText('')
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  async function handleDemo(idx) {
    setDemoLoading(idx)
    try {
      const result = await runScenario(idx)
      onResult(result)
    } catch (e) {
      console.error(e)
    } finally {
      setDemoLoading(null)
    }
  }

  return (
    <div className="flex flex-col gap-4">

      {/* 데모 시나리오 버튼 */}
      <div>
        <div className="text-xs font-mono text-muted uppercase tracking-widest mb-2">
          데모 시나리오
        </div>
        <div className="grid grid-cols-3 gap-1.5">
          {DEMO_LABELS.map(({ idx, label, desc, color }) => (
            <button
              key={idx}
              onClick={() => handleDemo(idx)}
              disabled={demoLoading === idx}
              className={`rounded border px-2 py-1.5 text-xs font-mono
                transition-all hover:opacity-80 active:scale-95
                ${color} bg-base
                ${demoLoading === idx ? 'opacity-40 cursor-not-allowed' : ''}`}
            >
              {demoLoading === idx ? (
                <span className="animate-pulse">처리 중...</span>
              ) : (
                <div>
                  <div className="font-bold">{label}</div>
                  <div className="opacity-70 text-[10px]">{desc}</div>
                </div>
              )}
            </button>
          ))}
        </div>
      </div>

      {/* 구분선 */}
      <div className="flex items-center gap-2">
        <div className="flex-1 h-px bg-border" />
        <span className="text-xs text-muted font-mono">또는 직접 입력</span>
        <div className="flex-1 h-px bg-border" />
      </div>

      {/* 부대 + 유형 선택 */}
      <div className="flex gap-2">
        <select
          value={unit}
          onChange={e => setUnit(e.target.value)}
          className="flex-1 bg-base border border-border rounded px-2 py-1.5
            text-xs font-mono text-text focus:outline-none focus:border-info"
        >
          {UNITS.map(u => (
            <option key={u.id} value={u.id}>{u.label}</option>
          ))}
        </select>
        <select
          value={type}
          onChange={e => setType(e.target.value)}
          className="w-28 bg-base border border-border rounded px-2 py-1.5
            text-xs font-mono text-text focus:outline-none focus:border-info"
        >
          {TYPES.map(t => <option key={t}>{t}</option>)}
        </select>
      </div>

      {/* 텍스트 입력 */}
      <textarea
        value={text}
        onChange={e => setText(e.target.value)}
        placeholder="전황 보고 내용을 입력하세요..."
        rows={5}
        className="bg-base border border-border rounded px-3 py-2
          text-xs font-mono text-text placeholder-muted resize-none
          focus:outline-none focus:border-info leading-relaxed"
      />

      {/* 제출 버튼 */}
      <button
        onClick={handleSubmit}
        disabled={loading || !text.trim()}
        className={`w-full py-2 rounded font-mono text-sm font-semibold
          transition-all active:scale-95
          ${loading || !text.trim()
            ? 'bg-border text-muted cursor-not-allowed'
            : 'bg-info text-base hover:opacity-90'}`}
      >
        {loading ? '파싱 중...' : '보고 제출'}
      </button>
    </div>
  )
}
