import { useState, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import { analyticsApi } from '../services/api'

const LANG_LABEL: Record<string,string> = { en:'English', hi:'Hindi', hinglish:'Hinglish', hi_roman:'Hindi (Roman)' }
const CONF_COLOR: Record<string,string> = { high:'#4ade80', medium:'#fbbf24', low:'#f87171' }

function StatCard({ label, value, sub, color }: { label:string; value:string|number; sub?:string; color?:string }) {
  return (
    <div className="card p-4">
      <p className="text-xs text-ink-500 uppercase tracking-wider font-head mb-1">{label}</p>
      <p className={`font-head font-bold text-2xl ${color || 'text-ink-100'}`}>{value}</p>
      {sub && <p className="text-xs text-ink-600 mt-0.5">{sub}</p>}
    </div>
  )
}

export default function AnalyticsPage() {
  const [overview, setOverview] = useState<any>(null)
  const [recent,   setRecent]   = useState<any[]>([])
  const [loading,  setLoading]  = useState(true)

  const load = async () => {
    try {
      const [ov, rc] = await Promise.allSettled([analyticsApi.overview(), analyticsApi.recent(15)])
      if (ov.status === 'fulfilled') setOverview(ov.value.data)
      if (rc.status === 'fulfilled') setRecent(rc.value.data)
    } finally { setLoading(false) }
  }

  useEffect(() => { load(); const t = setInterval(load, 15000); return () => clearInterval(t) }, [])

  if (loading) return <div className="flex items-center justify-center h-full text-ink-500 text-sm">Loading analytics…</div>

  const confPie = overview ? [
    { name:'High',   value: overview.high_confidence_pct   },
    { name:'Medium', value: overview.medium_confidence_pct },
    { name:'Low',    value: overview.low_confidence_pct    },
  ].filter(d => d.value > 0) : []

  const langBars = overview ? Object.entries(overview.queries_by_language || {}).map(([lang, count]) => ({
    name: LANG_LABEL[lang] || lang, count
  })) : []

  const termBars = (overview?.top_ambiguous_terms || []).slice(0, 7)

  return (
    <div className="flex flex-col h-full overflow-hidden">
      <div className="px-5 py-3.5 border-b border-ink-700 bg-ink-800 flex-shrink-0">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="font-head font-semibold text-ink-100 text-sm">Analytics</h2>
            <p className="text-ink-500 text-xs mt-0.5">Live query intelligence · refreshes every 15s</p>
          </div>
          {overview?.llm_provider_used && (
            <span className="text-xs font-mono bg-ink-700 border border-ink-600 text-ink-400 px-3 py-1 rounded-lg">
              LLM: {overview.llm_provider_used}
            </span>
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-5 space-y-5">
        {/* Stat cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          <StatCard label="Total Queries"    value={overview?.total_queries ?? 0} />
          <StatCard label="High Confidence"  value={`${overview?.high_confidence_pct ?? 0}%`}  sub="Direct answers"    color="text-green-400"/>
          <StatCard label="Clarification Rate" value={`${overview?.clarification_rate ?? 0}%`}  sub="Asked for context" color="text-yellow-400"/>
          <StatCard label="Avg Response"     value={overview?.avg_response_time_ms ? `${Math.round(overview.avg_response_time_ms)}ms` : '—'} />
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Confidence pie */}
          <div className="card p-4">
            <p className="text-xs font-head font-semibold text-ink-400 uppercase tracking-wider mb-3">Confidence Split</p>
            {confPie.length > 0 ? (
              <ResponsiveContainer width="100%" height={160}>
                <PieChart>
                  <Pie data={confPie} cx="50%" cy="50%" innerRadius={42} outerRadius={64} dataKey="value" paddingAngle={3}>
                    {confPie.map(e => <Cell key={e.name} fill={CONF_COLOR[e.name.toLowerCase()] || '#888'}/>)}
                  </Pie>
                  <Tooltip formatter={(v:any) => `${v}%`} contentStyle={{ background:'#1a1816', border:'1px solid #2e2e28', borderRadius:8, fontSize:12 }}/>
                </PieChart>
              </ResponsiveContainer>
            ) : <div className="h-40 flex items-center justify-center text-ink-600 text-xs">No data yet</div>}
            {confPie.length > 0 && (
              <div className="flex justify-center gap-4 mt-1">
                {confPie.map(e => (
                  <div key={e.name} className="flex items-center gap-1">
                    <span className="w-2 h-2 rounded-full" style={{ background: CONF_COLOR[e.name.toLowerCase()] }}/>
                    <span className="text-xs text-ink-400">{e.name} {e.value}%</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Language bar */}
          <div className="card p-4">
            <p className="text-xs font-head font-semibold text-ink-400 uppercase tracking-wider mb-3">Query Languages</p>
            {langBars.length > 0 ? (
              <ResponsiveContainer width="100%" height={160}>
                <BarChart data={langBars} barSize={24}>
                  <XAxis dataKey="name" tick={{ fontSize:10, fill:'#635b4f' }} axisLine={false} tickLine={false}/>
                  <YAxis tick={{ fontSize:10, fill:'#635b4f' }} axisLine={false} tickLine={false}/>
                  <Tooltip contentStyle={{ background:'#1a1816', border:'1px solid #2e2e28', borderRadius:8, fontSize:12 }}/>
                  <Bar dataKey="count" fill="#e8622a" radius={[4,4,0,0]}/>
                </BarChart>
              </ResponsiveContainer>
            ) : <div className="h-40 flex items-center justify-center text-ink-600 text-xs">No data yet</div>}
          </div>

          {/* Top ambiguous terms */}
          <div className="card p-4">
            <p className="text-xs font-head font-semibold text-ink-400 uppercase tracking-wider mb-3">Top Ambiguous Terms</p>
            {termBars.length > 0 ? (
              <div className="space-y-2">
                {termBars.map((t:any, i:number) => (
                  <div key={t.term} className="flex items-center gap-2">
                    <span className="text-[10px] font-mono text-ink-400 w-20 truncate">{t.term}</span>
                    <div className="flex-1 h-1.5 bg-ink-700 rounded-full overflow-hidden">
                      <div className="h-full bg-brand-500 rounded-full transition-all duration-500"
                        style={{ width: `${(t.count / (termBars[0]?.count||1)) * 100}%` }}/>
                    </div>
                    <span className="text-[10px] text-ink-600 font-mono w-5 text-right">{t.count}</span>
                  </div>
                ))}
              </div>
            ) : <div className="h-40 flex items-center justify-center text-ink-600 text-xs">No data yet</div>}
          </div>
        </div>

        {/* Recent queries */}
        <div className="card overflow-hidden">
          <div className="px-4 py-3 border-b border-ink-700">
            <p className="text-xs font-head font-semibold text-ink-400 uppercase tracking-wider">Recent Queries</p>
          </div>
          {recent.length === 0 ? (
            <p className="text-ink-600 text-xs py-8 text-center">No queries yet</p>
          ) : recent.map(q => (
            <div key={q.id} className="px-4 py-3 border-b border-ink-700 last:border-0 flex items-center gap-3 hover:bg-ink-700/20 transition-colors">
              <p className="flex-1 text-xs font-mono text-ink-300 truncate">{q.query}</p>
              <div className="flex items-center gap-2 flex-shrink-0">
                <span className={`badge-${q.confidence_level || 'high'}`}>{Math.round((q.confidence_score||0)*100)}%</span>
                <span className="badge-lang">{LANG_LABEL[q.language]||q.language}</span>
                {q.clarification_asked && <span className="text-[10px] text-yellow-500">clarified</span>}
                {q.response_time_ms && <span className="text-[10px] text-ink-700 font-mono">{q.response_time_ms}ms</span>}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
