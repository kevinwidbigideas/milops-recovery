// src/components/Header.jsx
import { useState, useEffect } from 'react'

export default function Header({ frontA, frontB }) {
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(t)
  }, [])

  const timeStr = time.toLocaleTimeString('ko-KR', { hour12: false })

  return (
    <header className="flex items-center justify-between px-6 py-3 border-b border-border bg-surface">
      {/* 좌: 시스템명 */}
      <div className="flex items-center gap-3">
        <div className="live-dot" />
        <span className="font-mono text-xs text-muted uppercase tracking-widest">LIVE</span>
        <span className="text-text font-semibold text-sm tracking-wide ml-2">
          MilOps-Recovery
        </span>
        <span className="text-muted text-xs font-mono ml-1">· 결심지원 시스템 v0.1</span>
      </div>

      {/* 중앙: 전선 상태 요약 */}
      <div className="flex gap-6">
        <FrontBadge id="FRONT-A" name="북부 전선" rec={frontA?.recommendation} posture="Offensive" />
        <FrontBadge id="FRONT-B" name="중부 전선" rec={frontB?.recommendation} posture="Defensive" />
      </div>

      {/* 우: 시각 */}
      <div className="font-mono text-sm text-muted tabular-nums">
        {timeStr}
      </div>
    </header>
  )
}

function FrontBadge({ id, name, rec, posture }) {
  return (
    <div className={`flex items-center gap-2 px-3 py-1 rounded border text-xs font-mono
      ${rec ? `rec-${rec} bg-rec-${rec}` : 'border-border text-muted'}`}>
      <span className="text-muted">{name}</span>
      <span className="font-bold">{rec || '—'}</span>
      <span className="text-muted opacity-60">{posture}</span>
    </div>
  )
}
