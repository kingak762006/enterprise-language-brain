import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: string
  confidence_score?: number
  confidence_level?: string
  detected_language?: string
  ambiguous_terms?: any[]
  needs_clarification?: boolean
  clarification_question?: string
  clarification_term?: string
  vocabulary_matched?: string[]
  response_time_ms?: number
  llm_provider?: string
}

interface User { id: string; email: string; username: string; full_name?: string; role: string; department_id?: string }

interface Store {
  user: User | null
  token: string | null
  sessionId: string | null
  messages: ChatMessage[]
  thinking: boolean
  activeView: 'chat' | 'admin' | 'analytics'
  sidebarOpen: boolean
  setAuth: (user: User, token: string) => void
  logout: () => void
  setSessionId: (id: string) => void
  addMessage: (m: ChatMessage) => void
  clearMessages: () => void
  setThinking: (v: boolean) => void
  setActiveView: (v: 'chat' | 'admin' | 'analytics') => void
  setSidebarOpen: (v: boolean) => void
}

export const useStore = create<Store>()(
  persist(
    (set) => ({
      user: null, token: null, sessionId: null,
      messages: [], thinking: false,
      activeView: 'chat', sidebarOpen: true,
      setAuth: (user, token) => { localStorage.setItem('elb_token', token); set({ user, token }) },
      logout: () => { localStorage.removeItem('elb_token'); set({ user: null, token: null, sessionId: null, messages: [] }) },
      setSessionId: (id) => set({ sessionId: id }),
      addMessage: (m) => set(s => ({ messages: [...s.messages, m] })),
      clearMessages: () => set({ messages: [], sessionId: null }),
      setThinking: (v) => set({ thinking: v }),
      setActiveView: (v) => set({ activeView: v }),
      setSidebarOpen: (v) => set({ sidebarOpen: v }),
    }),
    { name: 'elb-store', partialize: s => ({ user: s.user, token: s.token, sessionId: s.sessionId }) }
  )
)
