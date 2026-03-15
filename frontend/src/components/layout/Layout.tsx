import { useStore } from '../../store'

const NAV = [
  { id: 'chat' as const, label: 'Chat',
    icon: <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg> },
  { id: 'analytics' as const, label: 'Analytics',
    icon: <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg> },
  { id: 'admin' as const, label: 'Admin', adminOnly: true,
    icon: <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14M4.93 4.93a10 10 0 0 0 0 14.14"/></svg> },
]

export default function Layout({ children }: { children: React.ReactNode }) {
  const { user, logout, activeView, setActiveView, sidebarOpen, setSidebarOpen } = useStore()
  const visible = NAV.filter(n => !n.adminOnly || user?.role === 'admin')

  return (
    <div className="flex h-screen bg-ink-900 overflow-hidden">
      {/* Sidebar */}
      <aside className={`flex flex-col bg-ink-800 border-r border-ink-700 flex-shrink-0 transition-all duration-200 ${sidebarOpen ? 'w-52' : 'w-14'}`}>
        {/* Logo */}
        <div className="flex items-center gap-3 px-3.5 py-4 border-b border-ink-700">
          <div className="w-8 h-8 bg-brand-500 rounded-lg flex items-center justify-center flex-shrink-0 shadow-lg">
            <span className="font-head font-black text-white text-[10px] tracking-tight">ELB</span>
          </div>
          {sidebarOpen && (
            <div className="min-w-0">
              <p className="font-head font-bold text-ink-100 text-sm truncate leading-tight">Lang Brain</p>
              <p className="text-[10px] text-ink-500 truncate">Enterprise AI</p>
            </div>
          )}
        </div>

        {/* Nav */}
        <nav className="flex-1 p-2 space-y-0.5">
          {visible.map(item => (
            <button key={item.id} onClick={() => setActiveView(item.id)}
              className={`w-full flex items-center gap-3 px-2.5 py-2.5 rounded-lg transition-all text-xs
                ${activeView === item.id
                  ? 'bg-brand-500 text-white font-head font-semibold'
                  : 'text-ink-400 hover:text-ink-100 hover:bg-ink-700'}`}>
              <span className="flex-shrink-0">{item.icon}</span>
              {sidebarOpen && <span className="truncate">{item.label}</span>}
            </button>
          ))}
        </nav>

        {/* Footer */}
        <div className="p-2 border-t border-ink-700 space-y-0.5">
          {sidebarOpen && user && (
            <div className="px-2.5 py-2">
              <p className="text-xs font-medium text-ink-200 truncate">{user.full_name || user.username}</p>
              <div className="flex items-center gap-1.5 mt-0.5">
                <span className={`text-[9px] px-1.5 py-0.5 rounded font-head font-semibold ${user.role === 'admin' ? 'bg-brand-600/30 text-brand-400' : 'bg-ink-700 text-ink-400'}`}>{user.role}</span>
              </div>
            </div>
          )}
          <button onClick={logout}
            className="w-full flex items-center gap-3 px-2.5 py-2 rounded-lg text-ink-500 hover:text-ink-200 hover:bg-ink-700 transition-all text-xs">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16,17 21,12 16,7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
            {sidebarOpen && <span>Sign out</span>}
          </button>
          <button onClick={() => setSidebarOpen(!sidebarOpen)}
            className="w-full flex justify-center py-1.5 text-ink-700 hover:text-ink-500 transition-colors">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"
              className={`transition-transform ${sidebarOpen ? '' : 'rotate-180'}`}>
              <polyline points="15,18 9,12 15,6"/>
            </svg>
          </button>
        </div>
      </aside>

      {/* Content */}
      <main className="flex-1 min-w-0 overflow-hidden flex flex-col bg-ink-900">
        {children}
      </main>
    </div>
  )
}
