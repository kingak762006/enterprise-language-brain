import { useState, useEffect, useRef, useCallback } from 'react'
import { useStore } from '../store'
import { queryApi } from '../services/api'
import { elbWS } from '../services/ws'
import Message from '../components/chat/Message'

const EXAMPLES = [
  { q: 'Show apple performance for Q3',     hint: 'Fruit, brand, or stock?' },
  { q: 'Line band hai, check karo',         hint: 'Hinglish — network or prod?' },
  { q: 'Issue report bhejo HR ko',          hint: 'Mixed lang + dept context' },
  { q: 'Server down hai abhi',              hint: 'Urgency + IT context' },
  { q: 'Order status kya hai?',             hint: 'Sales or purchase order?' },
  { q: 'Performance review kab hogi?',      hint: 'System or employee review?' },
]

export default function ChatPage() {
  const { user, token, sessionId, setSessionId, messages, addMessage, clearMessages, thinking, setThinking } = useStore()
  const [input, setInput]   = useState('')
  const [wsReady, setWsReady] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Init session + WS
  useEffect(() => {
    let mounted = true
    const init = async () => {
      try {
        let sid = sessionId
        if (!sid) {
          const r = await queryApi.createSession()
          sid = r.data.id
          if (mounted) setSessionId(sid)
        }
        await elbWS.connect(sid!, token!)

        elbWS.on('auth_ok', () => { if (mounted) setWsReady(true) })
        elbWS.on('thinking', () => { if (mounted) setThinking(true) })
        elbWS.on('response', (msg: any) => {
          if (!mounted) return
          setThinking(false)
          const d = msg.data
          addMessage({
            id: Date.now().toString(),
            role: 'assistant',
            content: d.response || d.clarification_question || '(no response)',
            timestamp: new Date().toISOString(),
            confidence_score: d.confidence_score,
            confidence_level: d.confidence_level,
            detected_language: d.detected_language,
            ambiguous_terms: d.ambiguous_terms,
            needs_clarification: d.needs_clarification,
            clarification_question: d.clarification_question,
            clarification_term: d.clarification_term,
            vocabulary_matched: d.vocabulary_matched,
            response_time_ms: d.response_time_ms,
            llm_provider: d.llm_provider,
          })
        })
        elbWS.on('clarification_saved', (msg: any) => {
          if (mounted) addMessage({ id: Date.now().toString(), role: 'system', content: `✓ "${msg.term}" = ${msg.answer} (remembered for this session)`, timestamp: new Date().toISOString() })
        })

        if (mounted) addMessage({ id: 'welcome', role: 'system', content: `Connected · ${user?.username} · LLM ready`, timestamp: new Date().toISOString() })
      } catch (e) {
        console.error('WS init failed', e)
      }
    }
    if (token) init()
    return () => { mounted = false; elbWS.disconnect() }
  }, [])

  // Auto scroll
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, thinking])

  const send = useCallback((text?: string) => {
    const q = (text ?? input).trim()
    if (!q || thinking) return
    addMessage({ id: Date.now().toString(), role: 'user', content: q, timestamp: new Date().toISOString() })
    elbWS.query(q)
    setInput('')
    if (textareaRef.current) { textareaRef.current.style.height = 'auto' }
  }, [input, thinking, addMessage])

  const clarify = useCallback((term: string, answer: string) => {
    elbWS.clarify(term, answer)
  }, [])

  const handleKey = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() }
  }

  const resize = (el: HTMLTextAreaElement) => {
    el.style.height = 'auto'
    el.style.height = Math.min(el.scrollHeight, 128) + 'px'
  }

  const isEmpty = messages.length === 0

  return (
    <div className="flex flex-col h-full">
      {/* Top bar */}
      <div className="flex items-center justify-between px-5 py-3 border-b border-ink-700 bg-ink-800 flex-shrink-0">
        <div>
          <h2 className="font-head font-semibold text-ink-100 text-sm">Enterprise Language Brain</h2>
          <div className="flex items-center gap-1.5 mt-0.5">
            <span className={`w-1.5 h-1.5 rounded-full ${wsReady ? 'bg-green-400' : 'bg-yellow-400 animate-pulse'}`}/>
            <span className="text-xs text-ink-500">{wsReady ? 'Connected' : 'Connecting…'}</span>
          </div>
        </div>
        <button onClick={() => { clearMessages(); setWsReady(false) }}
          className="btn-ghost text-xs">Clear</button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-5 py-5 space-y-4">
        {isEmpty ? (
          <div className="flex flex-col items-center justify-center h-full gap-6 text-center py-8">
            <div className="w-14 h-14 bg-brand-500 rounded-2xl flex items-center justify-center shadow-xl">
              <span className="font-head font-black text-white text-base">ELB</span>
            </div>
            <div>
              <h3 className="font-head font-bold text-ink-200 text-lg">Ask in any language</h3>
              <p className="text-ink-500 text-xs mt-1 max-w-xs">English, Hindi, or Hinglish. ELB resolves ambiguity using your department context.</p>
            </div>
            <div className="grid grid-cols-2 gap-2 w-full max-w-lg">
              {EXAMPLES.map(ex => (
                <button key={ex.q} onClick={() => send(ex.q)}
                  className="text-left p-3 rounded-xl bg-ink-800 border border-ink-700 hover:border-brand-500 transition-colors group">
                  <p className="text-ink-200 text-xs font-mono group-hover:text-brand-400 transition-colors">{ex.q}</p>
                  <p className="text-ink-600 text-xs mt-1">{ex.hint}</p>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {messages.map(m => <Message key={m.id} message={m} onClarify={clarify}/>)}
            {thinking && (
              <div className="flex gap-3 animate-fade-in">
                <div className="w-8 h-8 rounded-lg bg-ink-700 border border-ink-600 flex items-center justify-center text-[10px] font-head font-black text-brand-400 flex-shrink-0">ELB</div>
                <div className="bg-ink-800 border border-ink-700 rounded-2xl rounded-tl-sm px-4 py-3 flex gap-1 items-center">
                  {[0,150,300].map(d => (
                    <span key={d} className="w-1.5 h-1.5 rounded-full bg-ink-500 animate-bounce" style={{ animationDelay: `${d}ms` }}/>
                  ))}
                </div>
              </div>
            )}
          </>
        )}
        <div ref={bottomRef}/>
      </div>

      {/* Input */}
      <div className="px-5 pb-5 pt-3 border-t border-ink-700 bg-ink-800 flex-shrink-0 space-y-2">
        {/* Quick chips */}
        {isEmpty && (
          <div className="flex gap-2 flex-wrap">
            {['Line band hai', 'Issue dikhao', 'Stock status?', 'Order release kab?'].map(c => (
              <button key={c} onClick={() => { setInput(c); textareaRef.current?.focus() }}
                className="text-xs bg-ink-700 border border-ink-600 text-ink-300 px-3 py-1 rounded-full hover:border-brand-500 hover:text-brand-400 transition-colors">
                {c}
              </button>
            ))}
          </div>
        )}
        <div className="flex gap-2 items-end">
          <textarea
            ref={textareaRef}
            rows={1}
            value={input}
            onChange={e => { setInput(e.target.value); resize(e.target) }}
            onKeyDown={handleKey}
            placeholder="Type in English, Hindi, or Hinglish… (Enter to send)"
            className="input flex-1 resize-none min-h-[44px] max-h-32 py-2.5 leading-relaxed"
          />
          <button onClick={() => send()} disabled={!input.trim() || thinking} className="btn-brand px-5 py-2.5 flex-shrink-0">
            Send →
          </button>
        </div>
        <p className="text-xs text-ink-700">Shift+Enter for new line · Department context applied automatically</p>
      </div>
    </div>
  )
}
