// src/components/SupplyBoard.jsx

export default function SupplyBoard({ data }) {
  const board     = data?.supply?.board ?? []
  const dispatches = data?.supply?.dispatches ?? []
  const roundTrip = data?.supply?.dispatches?.find(d => d.method === 'evac_return')

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <div className="text-xs font-mono text-muted uppercase tracking-widest">
          보급 우선순위
        </div>
        {roundTrip && (
          <div className="text-xs font-mono text-success flex items-center gap-1">
            <span>↩</span> 왕복 최적화
          </div>
        )}
      </div>

      {board.length === 0 ? (
        <div className="text-xs text-muted text-center py-6 border border-border rounded-lg">
          보충 필요 항목 없음
        </div>
      ) : (
        <div className="flex flex-col gap-1.5">
          {board.slice(0, 5).map((item, i) => (
            <SupplyCard key={i} item={item} rank={i + 1} dispatches={dispatches} />
          ))}
        </div>
      )}

      {/* 출동 현황 */}
      {dispatches.length > 0 && (
        <div className="mt-1">
          <div className="text-xs text-muted font-mono mb-1 uppercase tracking-widest">
            출동 현황
          </div>
          {dispatches.map((d, i) => (
            <DispatchCard key={i} dispatch={d} />
          ))}
        </div>
      )}
    </div>
  )
}

function SupplyCard({ item, rank, dispatches }) {
  const dispatched = dispatches.find(d =>
    d.cargo?.unit_id === item.unit_id &&
    (d.cargo?.role === item.role || d.cargo?.resource_type === item.resource_type)
  )

  const isPersonnel = item.type === 'personnel'

  return (
    <div className={`rounded-lg border p-3 text-xs font-mono
      ${dispatched ? 'border-success bg-green-950/20' : 'border-border bg-surface'}`}>

      <div className="flex items-center gap-2 mb-1.5">
        <span className="text-muted w-4">{rank}.</span>
        <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold
          ${isPersonnel ? 'bg-info/20 text-info' : 'bg-warning/20 text-warning'}`}>
          {isPersonnel ? '인력' : '물자'}
        </span>
        <span className="text-text font-bold">
          {isPersonnel ? item.role : item.resource_type}
        </span>
        {dispatched && <span className="ml-auto text-success">✓ 출동</span>}
      </div>

      <div className="flex flex-col gap-0.5 text-muted">
        <div className="flex justify-between">
          <span>부대</span>
          <span className="text-text">{item.unit_name ?? item.unit_id}</span>
        </div>
        {!isPersonnel && (
          <div className="flex justify-between">
            <span>잔량</span>
            <span className={`font-bold
              ${item.quantity_pct < 20 ? 'text-danger' :
                item.quantity_pct < 40 ? 'text-warning' : 'text-text'}`}>
              {item.quantity_pct?.toFixed(0)}%
            </span>
          </div>
        )}
        <div className="flex justify-between">
          <span>우선순위 점수</span>
          <span className="text-text font-bold">{item.priority_score?.toFixed(1)}</span>
        </div>
        <div className="text-muted opacity-70 mt-0.5 truncate">
          {item.reason}
        </div>
      </div>
    </div>
  )
}

function DispatchCard({ dispatch }) {
  const isRoundTrip = dispatch.method === 'evac_return'

  return (
    <div className={`rounded border px-3 py-2 text-xs font-mono mb-1.5 flex items-center gap-2
      ${isRoundTrip ? 'border-success/50 bg-green-950/10' : 'border-border bg-surface'}`}>
      <span className={isRoundTrip ? 'text-success' : 'text-warning'}>
        {isRoundTrip ? '↩' : '→'}
      </span>
      <span className="text-muted">{dispatch.vehicle_id}</span>
      <span className="text-text flex-1 truncate">{dispatch.note}</span>
      <span className="text-muted">ETA {dispatch.eta}분</span>
    </div>
  )
}
