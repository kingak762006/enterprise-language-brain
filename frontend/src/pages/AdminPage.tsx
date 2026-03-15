import { useState, useEffect } from 'react'
import { adminApi } from '../services/api'

type Tab = 'vocab' | 'departments' | 'patterns'

const TOAST_DURATION = 2800

export default function AdminPage() {
  const [tab, setTab]         = useState<Tab>('vocab')
  const [depts, setDepts]     = useState<any[]>([])
  const [vocab, setVocab]     = useState<any[]>([])
  const [patterns, setPatterns] = useState<any[]>([])
  const [loading, setLoading] = useState(false)
  const [toast, setToast]     = useState('')

  // Forms
  const [vf, setVf] = useState({ term:'', definition:'', aliases:'', dept_id:'', is_global:false })
  const [df, setDf] = useState({ name:'', code:'', description:'', context_keywords:'{}' })
  const [showVF, setShowVF] = useState(false)
  const [showDF, setShowDF] = useState(false)

  useEffect(() => { load() }, [])

  const load = async () => {
    setLoading(true)
    try {
      const [dr, vr, pr] = await Promise.allSettled([adminApi.getDepts(), adminApi.getVocab(), adminApi.getPatterns()])
      if (dr.status === 'fulfilled') setDepts(dr.value.data)
      if (vr.status === 'fulfilled') setVocab(vr.value.data)
      if (pr.status === 'fulfilled') setPatterns(pr.value.data)
    } finally { setLoading(false) }
  }

  const toast_ = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), TOAST_DURATION) }

  const addVocab = async (e: any) => {
    e.preventDefault()
    if (!vf.term || !vf.definition) { toast_('Term and definition required'); return }
    try {
      await adminApi.createVocab({ term: vf.term, definition: vf.definition, aliases: vf.aliases.split(',').map(s=>s.trim()).filter(Boolean), department_id: vf.dept_id || null, is_global: vf.is_global })
      setVf({ term:'', definition:'', aliases:'', dept_id:'', is_global:false })
      setShowVF(false)
      toast_(`"${vf.term}" added`)
      load()
    } catch (err: any) { toast_(err.response?.data?.detail || 'Error') }
  }

  const deleteVocab = async (id: string, term: string) => {
    if (!confirm(`Delete "${term}"?`)) return
    await adminApi.deleteVocab(id)
    toast_('Deleted')
    load()
  }

  const addDept = async (e: any) => {
    e.preventDefault()
    try {
      let kw = {}; try { kw = JSON.parse(df.context_keywords) } catch {}
      await adminApi.createDept({ name: df.name, code: df.code.toUpperCase(), description: df.description, context_keywords: kw })
      setDf({ name:'', code:'', description:'', context_keywords:'{}' })
      setShowDF(false)
      toast_(`Department ${df.code.toUpperCase()} created`)
      load()
    } catch (err: any) { toast_(err.response?.data?.detail || 'Error') }
  }

  const deleteDept = async (id: string, name: string) => {
    if (!confirm(`Delete department "${name}"?`)) return
    await adminApi.deleteDept(id)
    toast_('Department deleted')
    load()
  }

  const approvePattern = async (id: string, pattern: string, suggested: string) => {
    const def = window.prompt(`Define "${pattern}" for vocabulary:`, suggested || '')
    if (!def) return
    await adminApi.approvePattern(id, { term: pattern, definition: def, aliases: [], is_global: true })
    toast_(`"${pattern}" approved`)
    load()
  }

  const TABS: { id: Tab; label: string; count: number }[] = [
    { id: 'vocab',       label: 'Vocabulary',       count: vocab.length },
    { id: 'departments', label: 'Departments',       count: depts.length },
    { id: 'patterns',    label: 'Learned Patterns',  count: patterns.length },
  ]

  return (
    <div className="flex flex-col h-full overflow-hidden">
      {toast && (
        <div className="fixed bottom-5 right-5 z-50 bg-ink-700 border border-ink-600 text-ink-100 px-4 py-2.5 rounded-xl text-xs shadow-xl animate-slide-up">
          {toast}
        </div>
      )}

      {/* Header */}
      <div className="px-5 py-3.5 border-b border-ink-700 bg-ink-800 flex-shrink-0">
        <h2 className="font-head font-semibold text-ink-100 text-sm">Admin Panel</h2>
        <p className="text-ink-500 text-xs mt-0.5">Manage vocabulary, departments, and learned patterns</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 px-5 py-2.5 border-b border-ink-700 bg-ink-800 flex-shrink-0">
        {TABS.map(t => (
          <button key={t.id} onClick={() => setTab(t.id)}
            className={`px-3 py-1.5 text-xs font-head font-semibold rounded-lg transition-all
              ${tab === t.id ? 'bg-brand-500 text-white' : 'text-ink-400 hover:text-ink-200 hover:bg-ink-700'}`}>
            {t.label}
            {t.count > 0 && <span className={`ml-1.5 text-[10px] px-1.5 py-0.5 rounded-full ${tab===t.id?'bg-brand-600':'bg-ink-700'}`}>{t.count}</span>}
          </button>
        ))}
      </div>

      <div className="flex-1 overflow-y-auto p-5">

        {/* ── VOCAB ─────────────────────────────────────────────────────────── */}
        {tab === 'vocab' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-head font-semibold text-ink-200 text-sm">Enterprise Vocabulary</h3>
              <button onClick={() => setShowVF(!showVF)} className="btn-brand text-xs py-1.5 px-3">+ Add Term</button>
            </div>

            {showVF && (
              <form onSubmit={addVocab} className="card p-4 space-y-3">
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs text-ink-500 mb-1 block">Term *</label>
                    <input className="input" value={vf.term} onChange={e=>setVf({...vf,term:e.target.value})} placeholder="apple" required/>
                  </div>
                  <div>
                    <label className="text-xs text-ink-500 mb-1 block">Aliases (comma-separated)</label>
                    <input className="input" value={vf.aliases} onChange={e=>setVf({...vf,aliases:e.target.value})} placeholder="AAPL, apple brand"/>
                  </div>
                </div>
                <div>
                  <label className="text-xs text-ink-500 mb-1 block">Definition *</label>
                  <input className="input" value={vf.definition} onChange={e=>setVf({...vf,definition:e.target.value})} placeholder="What does this mean in your org?" required/>
                </div>
                <div className="grid grid-cols-2 gap-3 items-end">
                  <div>
                    <label className="text-xs text-ink-500 mb-1 block">Department</label>
                    <select className="input" value={vf.dept_id} onChange={e=>setVf({...vf,dept_id:e.target.value})}>
                      <option value="">Global (all departments)</option>
                      {depts.map(d=><option key={d.id} value={d.id}>{d.name}</option>)}
                    </select>
                  </div>
                  <label className="flex items-center gap-2 text-xs text-ink-300 cursor-pointer pb-2">
                    <input type="checkbox" checked={vf.is_global} onChange={e=>setVf({...vf,is_global:e.target.checked})} className="rounded"/>
                    Global term
                  </label>
                </div>
                <div className="flex gap-2">
                  <button type="submit" className="btn-brand text-xs py-1.5">Save</button>
                  <button type="button" onClick={()=>setShowVF(false)} className="btn-ghost text-xs py-1.5">Cancel</button>
                </div>
              </form>
            )}

            {loading ? <p className="text-ink-500 text-xs py-4 text-center">Loading…</p> : (
              <div className="card divide-y divide-ink-700">
                {vocab.length === 0 ? (
                  <p className="text-ink-600 text-xs py-8 text-center">No custom vocabulary yet.</p>
                ) : vocab.map(vt => (
                  <div key={vt.id} className="p-3.5 flex items-start justify-between gap-3 hover:bg-ink-700/30 transition-colors">
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="font-mono text-brand-400 text-xs font-medium">{vt.term}</span>
                        {vt.is_global && <span className="text-[10px] bg-blue-900/30 border border-blue-700/40 text-blue-400 px-1.5 py-0.5 rounded-full">global</span>}
                        {(vt.aliases||[]).map((a:string) => <span key={a} className="text-[10px] bg-ink-700 text-ink-400 px-1.5 py-0.5 rounded-full">{a}</span>)}
                      </div>
                      <p className="text-ink-300 text-xs mt-0.5">{vt.definition}</p>
                      <p className="text-ink-600 text-[10px] mt-0.5">{vt.usage_count} uses</p>
                    </div>
                    <button onClick={()=>deleteVocab(vt.id, vt.term)} className="text-ink-600 hover:text-red-400 text-xs transition-colors flex-shrink-0">✕</button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* ── DEPARTMENTS ──────────────────────────────────────────────────── */}
        {tab === 'departments' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-head font-semibold text-ink-200 text-sm">Departments</h3>
              <button onClick={()=>setShowDF(!showDF)} className="btn-brand text-xs py-1.5 px-3">+ Add</button>
            </div>

            {showDF && (
              <form onSubmit={addDept} className="card p-4 space-y-3">
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs text-ink-500 mb-1 block">Name *</label>
                    <input className="input" value={df.name} onChange={e=>setDf({...df,name:e.target.value})} placeholder="Information Technology" required/>
                  </div>
                  <div>
                    <label className="text-xs text-ink-500 mb-1 block">Code *</label>
                    <input className="input uppercase" value={df.code} onChange={e=>setDf({...df,code:e.target.value})} placeholder="IT" required/>
                  </div>
                </div>
                <div>
                  <label className="text-xs text-ink-500 mb-1 block">Description</label>
                  <input className="input" value={df.description} onChange={e=>setDf({...df,description:e.target.value})} placeholder="Brief description"/>
                </div>
                <div>
                  <label className="text-xs text-ink-500 mb-1 block">Context Keywords (JSON)</label>
                  <textarea className="input font-mono text-xs" rows={3} value={df.context_keywords}
                    onChange={e=>setDf({...df,context_keywords:e.target.value})}
                    placeholder='{"issue": "support ticket", "down": "system unavailable"}'/>
                </div>
                <div className="flex gap-2">
                  <button type="submit" className="btn-brand text-xs py-1.5">Create</button>
                  <button type="button" onClick={()=>setShowDF(false)} className="btn-ghost text-xs py-1.5">Cancel</button>
                </div>
              </form>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {depts.map(d => (
                <div key={d.id} className="card p-4">
                  <div className="flex items-start justify-between mb-2">
                    <div>
                      <span className="font-mono text-xs bg-brand-600/20 border border-brand-600/40 text-brand-400 px-2 py-0.5 rounded-md">{d.code}</span>
                      <h4 className="font-head font-semibold text-ink-200 text-sm mt-1.5">{d.name}</h4>
                      {d.description && <p className="text-ink-500 text-xs">{d.description}</p>}
                    </div>
                    <button onClick={()=>deleteDept(d.id, d.name)} className="text-ink-700 hover:text-red-400 text-xs transition-colors">✕</button>
                  </div>
                  {Object.keys(d.context_keywords).length > 0 && (
                    <div className="mt-2 pt-2 border-t border-ink-700 space-y-1">
                      {Object.entries(d.context_keywords).slice(0,4).map(([k,v]) => (
                        <div key={k} className="flex gap-2 text-xs">
                          <span className="text-ink-500 font-mono w-20 flex-shrink-0">{k}</span>
                          <span className="text-ink-400">→ {v as string}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ── PATTERNS ─────────────────────────────────────────────────────── */}
        {tab === 'patterns' && (
          <div className="space-y-4">
            <div>
              <h3 className="font-head font-semibold text-ink-200 text-sm">Learned Patterns</h3>
              <p className="text-ink-500 text-xs mt-0.5">Terms that appeared frequently in queries — review and promote to vocabulary.</p>
            </div>
            {patterns.length === 0 ? (
              <div className="card p-8 text-center">
                <p className="text-ink-500 text-sm">No patterns yet.</p>
                <p className="text-ink-700 text-xs mt-1">Patterns surface after repeated use of ambiguous terms.</p>
              </div>
            ) : (
              <div className="card divide-y divide-ink-700">
                {patterns.map((p:any) => (
                  <div key={p.id} className="p-3.5 flex items-start justify-between gap-3">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-yellow-400 text-xs">"{p.pattern}"</span>
                        <span className="text-ink-600 text-xs">{p.occurrences}×</span>
                        <span className="text-[10px] bg-purple-900/30 border border-purple-700/40 text-purple-400 px-1.5 py-0.5 rounded-full">{Math.round(p.confidence*100)}% conf</span>
                      </div>
                      {p.suggested_interpretation && (
                        <p className="text-ink-400 text-xs mt-0.5">Suggestion: {p.suggested_interpretation}</p>
                      )}
                    </div>
                    <button onClick={()=>approvePattern(p.id, p.pattern, p.suggested_interpretation||'')}
                      className="text-xs bg-green-900/20 border border-green-700/40 text-green-400 hover:bg-green-900/40 px-3 py-1.5 rounded-lg transition-colors flex-shrink-0">
                      Approve →
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
