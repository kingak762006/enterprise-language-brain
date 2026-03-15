import { useState } from 'react'
import { authApi } from '../services/api'
import { useStore } from '../store'

export default function LoginPage() {
  const { setAuth } = useStore()
  const [tab, setTab]   = useState<'login'|'register'>('login')
  const [form, setForm] = useState({ username:'', password:'', email:'', full_name:'' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const set = (k: string) => (e: any) => setForm(f => ({ ...f, [k]: e.target.value }))

  const login = async (e: any) => {
    e.preventDefault(); setLoading(true); setError('')
    try {
      const r = await authApi.login(form.username, form.password)
      setAuth(r.data.user, r.data.access_token)
    } catch (err: any) { setError(err.response?.data?.detail || 'Login failed') }
    finally { setLoading(false) }
  }

  const register = async (e: any) => {
    e.preventDefault(); setLoading(true); setError('')
    try {
      await authApi.register({ username: form.username, password: form.password, email: form.email, full_name: form.full_name })
      const r = await authApi.login(form.username, form.password)
      setAuth(r.data.user, r.data.access_token)
    } catch (err: any) { setError(err.response?.data?.detail || 'Registration failed') }
    finally { setLoading(false) }
  }

  return (
    <div className="min-h-screen bg-ink-900 flex items-center justify-center p-4">
      <div className="w-full max-w-sm">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 bg-brand-500 rounded-2xl mb-4 shadow-xl">
            <span className="font-head font-black text-white text-lg tracking-tight">ELB</span>
          </div>
          <h1 className="font-head font-bold text-xl text-ink-100">Enterprise Language Brain</h1>
          <p className="text-ink-400 text-xs mt-1">Context-Aware Multilingual Intelligence</p>
        </div>

        <div className="card p-6">
          {/* Tab */}
          <div className="flex gap-1 bg-ink-900 p-1 rounded-lg mb-5">
            {(['login','register'] as const).map(t => (
              <button key={t} onClick={() => { setTab(t); setError('') }}
                className={`flex-1 py-1.5 text-xs font-head font-semibold rounded-md capitalize transition-all
                  ${tab===t ? 'bg-brand-500 text-white' : 'text-ink-400 hover:text-ink-200'}`}>
                {t}
              </button>
            ))}
          </div>

          {error && <div className="mb-4 p-3 bg-red-900/30 border border-red-700/50 rounded-lg text-red-400 text-xs">{error}</div>}

          <form onSubmit={tab === 'login' ? login : register} className="space-y-3">
            {tab === 'register' && <>
              <div>
                <label className="block text-xs text-ink-400 mb-1">Full Name</label>
                <input className="input" value={form.full_name} onChange={set('full_name')} placeholder="Atharva Koranne"/>
              </div>
              <div>
                <label className="block text-xs text-ink-400 mb-1">Email *</label>
                <input type="email" className="input" value={form.email} onChange={set('email')} placeholder="you@company.com" required/>
              </div>
            </>}
            <div>
              <label className="block text-xs text-ink-400 mb-1">Username *</label>
              <input className="input" value={form.username} onChange={set('username')} placeholder={tab==='login'?'admin':'yourname'} required/>
            </div>
            <div>
              <label className="block text-xs text-ink-400 mb-1">Password *</label>
              <input type="password" className="input" value={form.password} onChange={set('password')} placeholder="••••••••" required/>
            </div>
            <button type="submit" disabled={loading} className="btn-brand w-full mt-1">
              {loading ? 'Please wait…' : tab === 'login' ? 'Sign In' : 'Create Account'}
            </button>
          </form>

          <p className="text-center text-xs text-ink-600 mt-4">
            Default: <code className="bg-ink-700 px-1 rounded text-ink-400">admin</code> / <code className="bg-ink-700 px-1 rounded text-ink-400">Admin@1234</code>
          </p>
        </div>
      </div>
    </div>
  )
}
