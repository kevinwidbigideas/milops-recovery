// src/components/EvacQueue.jsx

const TRIAGE_ORDER = { '위급': 0, '중상': 1, '경상': 2, '정신적': 3 }

export default function EvacQueue({ data }) {
  const queue = data?.evacuation?.queue ?? []
  const deferred = data?.evacuation?.deferred ?? []

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <div className="text-xs font-mono text-muted uppercase tracking-widest">
          후송 큐
        </div>
        <div className="text-xs font-mono text-muted">
          {queue.length}명 처리 중 {deferred.length > 0 && `· ${deferred.length}명 현장처치`}
        </div>
      </div>

      {queue.length === 0 ? (
        <div className="text-xs text-muted text-center py-6 border border-border rounded-lg">
          대기 중인 후송 없음
        </div>
      ) : (
        <div className="flex flex-col gap-1.5">
          {queue.map((c, i) => (
            <CasualtyCard key={c.casualty_id ?? i} casualty={c} rank={i + 1} />
          ))}
        </div>
      )}

      {deferred.length > 0 && (
        <div className="mt-1">
          <div className="text-xs text-muted font-mono mb-1">현장 처치 (공세 유지 중)</div>
          {deferred.map((c, i) => (
            <div key={i} className="text-xs font-mono text-muted px-2 py-1
              border border-border rounded mb-1 flex items-center gap-2">
              <span className="triage-경상">●</span>
              <span>{c.casualty_id}</span>
              <span className="ml-auto opacity-60">{c.note}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function CasualtyCard({ casualty, rank }) {
  const {
    casualty_id, triage, role, waiting_minutes,
    evac_unit, facility_name, eta_minutes, requires_human_review, note
  } = casualty

  return (
    <div className={`rounded-lg border p-3 text-xs font-mono
      ${requires_human_review
        ? 'border-info bg-blue-950/20'
        : triage === '위급' ? 'border-danger bg-red-950/20'
        : triage === '중상' ? 'border-warning bg-yellow-950/20'
        : 'border-border bg-surface'}`}>

      {/* 상단 */}
      <div className="flex items-center gap-2 mb-2">
        <span className="text-muted w-4">{rank}.</span>
        <span className={`font-bold triage-${triage}`}>{triage}</span>
        <span className="text-text">{role}</span>
        {requires_human_review && (
          <span className="ml-auto text-info border border-info rounded px-1">
            군의관 승인 필요
          </span>
        )}
      </div>

      {/* 후송 정보 */}
      <div className="flex flex-col gap-0.5 text-muted">
        <div className="flex justify-between">
          <span>대기</span>
          <span className="text-text">{waiting_minutes}분</span>
        </div>
        <div className="flex justify-between">
          <span>수송</span>
          <span className="text-text">{evac_unit ?? '배정 대기'}</span>
        </div>
        <div className="flex justify-between">
          <span>목적지</span>
          <span className="text-text truncate ml-2">{facility_name ?? '—'}</span>
        </div>
        <div className="flex justify-between">
          <span>ETA</span>
          <span className={`font-bold ${eta_minutes < 20 ? 'text-danger' : 'text-text'}`}>
            {eta_minutes != null ? `${eta_minutes}분` : '—'}
          </span>
        </div>
      </div>
    </div>
  )
}
