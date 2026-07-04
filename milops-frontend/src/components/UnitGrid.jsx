// src/components/UnitGrid.jsx

const STATUS_STYLE = {
  Active:    'border-success/40 text-success',
  Critical:  'border-danger   text-danger   bg-red-950/20',
  Withdrawn: 'border-muted    text-muted',
}

const REC_DOT = {
  ADVANCE:     'bg-success',
  HOLD:        'bg-info',
  CONSOLIDATE: 'bg-warning',
  WITHDRAW:    'bg-danger',
}

export default function UnitGrid({ units }) {
  if (!units?.length) {
    return (
      <div className="text-xs text-muted text-center py-4 border border-border rounded-lg">
        유닛 데이터 없음
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-1">
      <div className="text-xs font-mono text-muted uppercase tracking-widest mb-1">
        유닛 상태
      </div>
      <div className="grid grid-cols-2 gap-1.5">
        {units.map((u, i) => <UnitCard key={i} unit={u} />)}
      </div>
    </div>
  )
}

function UnitCard({ unit }) {
  const {
    unit_id, unit_name, unit_recommendation,
    force_score, sustainable_days,
    vacancies, critical_resources, cascade_matching, reason
  } = unit

  const status = force_score >= 60 ? 'Active' : force_score >= 30 ? 'Critical' : 'Withdrawn'

  return (
    <div className={`rounded-lg border p-2.5 text-xs font-mono
      ${STATUS_STYLE[status] ?? 'border-border text-text'}`}>

      {/* 상단 */}
      <div className="flex items-center gap-1.5 mb-1.5">
        {unit_recommendation && (
          <div className={`w-2 h-2 rounded-full shrink-0 ${REC_DOT[unit_recommendation] ?? 'bg-muted'}`} />
        )}
        <span className="font-bold truncate">{unit_name ?? unit_id}</span>
        <span className="ml-auto tabular-nums">{force_score?.toFixed(0)}</span>
      </div>

      {/* 지속가능일 */}
      <div className="flex justify-between text-muted mb-1">
        <span>지속가능일</span>
        <span className={`${sustainable_days < 3 ? 'text-danger' :
          sustainable_days < 7 ? 'text-warning' : 'text-success'}`}>
          {sustainable_days?.toFixed(1)}일
        </span>
      </div>

      {/* 결원 */}
      {vacancies?.length > 0 && (
        <div className="flex flex-wrap gap-1 mt-1">
          {vacancies.map((v, i) => (
            <span key={i} className="px-1.5 py-0.5 bg-warning/15 text-warning rounded text-[10px]">
              {v} 결원
            </span>
          ))}
        </div>
      )}

      {/* 물자 부족 */}
      {critical_resources?.length > 0 && (
        <div className="flex flex-wrap gap-1 mt-1">
          {critical_resources.map((r, i) => (
            <span key={i} className="px-1.5 py-0.5 bg-danger/15 text-danger rounded text-[10px]">
              {r} 부족
            </span>
          ))}
        </div>
      )}

      {/* 캐스케이드 매칭 */}
      {cascade_matching?.matched_from && (
        <div className="mt-1.5 text-[10px] text-success border-t border-success/20 pt-1">
          ↩ {cascade_matching.vacancy_role} ← {cascade_matching.match_type}
        </div>
      )}
    </div>
  )
}
