// src/components/FrontPanel.jsx
import { useState } from 'react'

const REC_LABEL = {
  ADVANCE:     '공세 지속',
  HOLD:        '전선 유지',
  CONSOLIDATE: '보급 대기',
  WITHDRAW:    '철수',
}

const SCORE_BAR_COLOR = {
  mission:   'bg-info',
  force:     'bg-success',
  advantage: 'bg-warning',
}

export default function FrontPanel({ label, data, loading }) {
  const [showSimilar, setShowSimilar] = useState(false)

  if (loading) return <PanelSkeleton label={label} />
  if (!data) return <PanelEmpty label={label} />

  const { scores, recommendation, reason, similar_cases, confidence, posture } = data

  return (
    <div className={`rounded-lg border p-4 flex flex-col gap-3
      bg-rec-${recommendation} border-current rec-${recommendation} rec-flash`}>

      {/* 상단: 전선명 + 권고 */}
      <div className="flex items-start justify-between">
        <div>
          <div className="text-xs font-mono text-muted uppercase tracking-widest mb-1">
            {label} · {posture}
          </div>
          <div className={`text-2xl font-bold rec-${recommendation}`}>
            {recommendation}
          </div>
          <div className="text-xs text-muted mt-0.5">
            {REC_LABEL[recommendation]}
          </div>
        </div>
        <div className="text-right">
          <div className="font-mono text-3xl font-bold text-text tabular-nums">
            {scores?.total?.toFixed(1)}
          </div>
          <div className="text-xs text-muted">종합점수</div>
          <div className={`text-xs mt-1 font-mono
            ${confidence === '높음' ? 'text-success' :
              confidence === '중간' ? 'text-warning' : 'text-muted'}`}>
            신뢰도 {confidence}
          </div>
        </div>
      </div>

      {/* 3축 점수 바 */}
      <div className="flex flex-col gap-1.5">
        {[
          { key: 'mission',   label: '전황',   val: scores?.mission },
          { key: 'force',     label: '전투력', val: scores?.force },
          { key: 'advantage', label: '상대우위', val: scores?.advantage },
        ].map(({ key, label: lbl, val }) => (
          <div key={key} className="flex items-center gap-2">
            <span className="text-xs font-mono text-muted w-14 shrink-0">{lbl}</span>
            <div className="flex-1 h-1.5 bg-border rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all duration-700 ${SCORE_BAR_COLOR[key]}`}
                style={{ width: `${val ?? 0}%` }}
              />
            </div>
            <span className="text-xs font-mono text-muted w-8 text-right tabular-nums">
              {val?.toFixed(0)}
            </span>
          </div>
        ))}
      </div>

      {/* 판단 근거 */}
      <div className="text-xs text-muted bg-base rounded px-3 py-2 font-mono leading-relaxed">
        {reason}
      </div>

      {/* 유사 사례 */}
      {similar_cases?.length > 0 && (
        <div>
          <button
            onClick={() => setShowSimilar(v => !v)}
            className="text-xs text-muted hover:text-text transition-colors flex items-center gap-1"
          >
            <span>{showSimilar ? '▾' : '▸'}</span>
            유사 사례 {similar_cases.length}건
          </button>
          {showSimilar && (
            <div className="mt-2 flex flex-col gap-1">
              {similar_cases.map((c, i) => (
                <div key={i} className="flex items-center gap-2 text-xs font-mono">
                  <span className={`w-1.5 h-1.5 rounded-full shrink-0
                    ${c.mission_achieved ? 'bg-success' : 'bg-danger'}`} />
                  <span className="text-muted w-20">{c.date}</span>
                  <span className={`rec-${c.decision_made}`}>{c.decision_made}</span>
                  <span className="text-muted">→ {c.outcome}</span>
                  <span className="ml-auto text-muted">{c.similarity}%</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function PanelSkeleton({ label }) {
  return (
    <div className="rounded-lg border border-border p-4 animate-pulse">
      <div className="text-xs font-mono text-muted mb-3">{label}</div>
      <div className="h-8 bg-border rounded w-32 mb-2" />
      <div className="h-1.5 bg-border rounded w-full mb-1" />
      <div className="h-1.5 bg-border rounded w-4/5 mb-1" />
      <div className="h-1.5 bg-border rounded w-3/5" />
    </div>
  )
}

function PanelEmpty({ label }) {
  return (
    <div className="rounded-lg border border-border p-4 flex flex-col items-center justify-center h-40">
      <div className="text-xs font-mono text-muted mb-2">{label}</div>
      <div className="text-muted text-sm">보고 대기 중</div>
    </div>
  )
}
