// src/App.jsx
import { useState, useCallback } from 'react'
import Header from './components/Header'
import FrontPanel from './components/FrontPanel'
import SitrepInput from './components/SitrepInput'
import EvacQueue from './components/EvacQueue'
import SupplyBoard from './components/SupplyBoard'
import UnitGrid from './components/UnitGrid'

const INITIAL_STATE = {
  frontA: null,
  frontB: null,
  evac: null,
  supply: null,
  units: [],
  log: [],
}

export default function App() {
  const [state, setState] = useState(INITIAL_STATE)
  const [loading, setLoading] = useState(false)

  const handleResult = useCallback((result) => {
    if (!result) return

    const front   = result.step2_decide?.front
    const units   = result.step2_decide?.units ?? []
    const execute = result.step3_execute

    const isFrontA = front?.front_id === 'FRONT-A'

    setState(prev => ({
      ...prev,
      frontA: isFrontA ? front : prev.frontA,
      frontB: !isFrontA ? front : prev.frontB,
      evac:   execute ?? prev.evac,
      supply: execute ?? prev.supply,
      units:  units.length ? units : prev.units,
      log: [
        {
          time: new Date().toLocaleTimeString('ko-KR', { hour12: false }),
          label: result.scenario ?? `${result.parsed?.report_type ?? '보고'} 처리`,
          rec:   front?.recommendation,
        },
        ...prev.log.slice(0, 9),
      ],
    }))
  }, [])

  return (
    <div className="min-h-screen bg-base flex flex-col">

      {/* 헤더 */}
      <Header frontA={state.frontA} frontB={state.frontB} />

      {/* 메인 */}
      <div className="flex-1 grid grid-cols-12 gap-3 p-3 overflow-hidden">

        {/* 좌: 보고 입력 + 활동 로그 */}
        <div className="col-span-3 flex flex-col gap-3 overflow-y-auto">
          <div className="bg-surface rounded-lg border border-border p-4">
            <SitrepInput onResult={handleResult} />
          </div>

          {/* 활동 로그 */}
          <div className="bg-surface rounded-lg border border-border p-4 flex-1">
            <div className="text-xs font-mono text-muted uppercase tracking-widest mb-2">
              활동 로그
            </div>
            {state.log.length === 0 ? (
              <div className="text-xs text-muted text-center py-4">
                시나리오를 실행하거나 보고를 제출하세요
              </div>
            ) : (
              <div className="flex flex-col gap-1.5">
                {state.log.map((l, i) => (
                  <div key={i} className="flex items-center gap-2 text-xs font-mono">
                    <span className="text-muted w-16 tabular-nums">{l.time}</span>
                    <span className="text-text flex-1 truncate">{l.label}</span>
                    {l.rec && (
                      <span className={`rec-${l.rec} text-[10px] font-bold`}>{l.rec}</span>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* 중앙: 전선 판단 + 유닛 그리드 */}
        <div className="col-span-5 flex flex-col gap-3 overflow-y-auto">

          {/* 두 전선 판단 */}
          <div className="grid grid-cols-2 gap-3">
            <FrontPanel
              label="전선A · 북부 (공세)"
              data={state.frontA}
              loading={loading}
            />
            <FrontPanel
              label="전선B · 중부 (방어)"
              data={state.frontB}
              loading={loading}
            />
          </div>

          {/* 유닛 그리드 */}
          <div className="bg-surface rounded-lg border border-border p-4 flex-1">
            <UnitGrid units={state.units} />
          </div>
        </div>

        {/* 우: 후송 큐 + 보급 보드 */}
        <div className="col-span-4 flex flex-col gap-3 overflow-y-auto">
          <div className="bg-surface rounded-lg border border-border p-4">
            <EvacQueue data={state.evac} />
          </div>
          <div className="bg-surface rounded-lg border border-border p-4 flex-1">
            <SupplyBoard data={state.supply} />
          </div>
        </div>

      </div>

      {/* 푸터 */}
      <footer className="border-t border-border px-6 py-2 flex items-center justify-between">
        <span className="text-xs font-mono text-muted">
          MilOps-Recovery · Ontology-Based Decision Support · T3 Battle Network & Sustainment
        </span>
        <span className="text-xs font-mono text-muted">
          Semantic → Kinetic → Dynamic
        </span>
      </footer>

    </div>
  )
}
