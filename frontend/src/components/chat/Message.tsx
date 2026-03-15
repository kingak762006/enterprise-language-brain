import ReactMarkdown from 'react-markdown'
import { formatDistanceToNow } from 'date-fns'
import type { ChatMessage } from '../../store'

const LANG: Record<string, string> = { en:'English', hi:'Hindi', hinglish:'Hinglish', hi_roman:'Hindi (Roman)' }

interface Props { message: ChatMessage; onClarify: (term: string, answer: string) => void }

export default function Message({ message: m, onClarify }: Props) {
  const isUser = m.role === 'user'
  const isSys  = m.role === 'system'

  if (isSys) return (
    <div className="flex justify-center my-1">
      <span className="text-xs text-ink-500 bg-ink-800 px-3 py-1 rounded-full">{m.content}</span>
    </div>
  )

  return (
    <div className={`flex gap-3 animate-slide-up ${isUser ? 'flex-row-reverse' : ''}`}>
      {/* Avatar */}
      <div className={`w-8 h-8 rounded-lg flex-shrink-0 flex items-center justify-center text-[10px] font-head font-black
        ${isUser ? 'bg-brand-500 text-white' : 'bg-ink-700 text-brand-400 border border-ink-600'}`}>
        {isUser ? 'U' : 'ELB'}
      </div>

      <div className={`max-w-[78%] flex flex-col gap-1.5 ${isUser ? 'items-end' : ''}`}>
        {/* Bubble */}
        <div className={`px-4 py-3 rounded-2xl text-sm leading-relaxed
          ${isUser
            ? 'bg-brand-500 text-white rounded-tr-sm'
            : 'bg-ink-800 border border-ink-700 text-ink-100 rounded-tl-sm'}`}>
          {isUser
            ? <p>{m.content}</p>
            : <ReactMarkdown components={{
                p: ({children}) => <p className="mb-2 last:mb-0">{children}</p>,
                ul: ({children}) => <ul className="list-disc list-inside mb-2 space-y-0.5">{children}</ul>,
                li: ({children}) => <li className="text-sm">{children}</li>,
                strong: ({children}) => <strong className="font-semibold text-ink-50">{children}</strong>,
                code: ({children}) => <code className="bg-ink-900 text-brand-400 px-1 py-0.5 rounded text-xs font-mono">{children}</code>,
              }}>{m.content}</ReactMarkdown>
          }
        </div>

        {/* Meta pills */}
        {!isUser && (m.confidence_level || m.detected_language) && (
          <div className="flex flex-wrap gap-1.5 px-1">
            {m.detected_language && <span className="badge-lang">{LANG[m.detected_language] || m.detected_language}</span>}
            {m.confidence_level && (
              <span className={`badge-${m.confidence_level}`}>
                {Math.round((m.confidence_score || 0) * 100)}% conf
              </span>
            )}
            {m.ambiguous_terms?.map((t: any) => (
              <span key={t.term}
                className={`text-xs px-2 py-0.5 rounded-full border ${t.resolved ? 'bg-green-900/20 border-green-700/40 text-green-400' : 'bg-yellow-900/20 border-yellow-700/40 text-yellow-400'}`}>
                {t.term}{t.resolved && <span className="opacity-60 ml-1">→ {t.resolved}</span>}
              </span>
            ))}
            {m.vocabulary_matched && m.vocabulary_matched.length > 0 && (
              <span className="text-xs text-brand-400">✓ vocab: {m.vocabulary_matched.join(', ')}</span>
            )}
            {m.llm_provider && <span className="text-xs text-ink-600 font-mono">{m.llm_provider}</span>}
            {m.response_time_ms && <span className="text-xs text-ink-700 font-mono">{m.response_time_ms}ms</span>}
          </div>
        )}

        {/* Clarification widget */}
        {!isUser && m.needs_clarification && m.clarification_question && (
          <div className="bg-yellow-950/40 border border-yellow-800/40 rounded-xl p-3 max-w-sm">
            <p className="text-yellow-400 text-xs mb-2.5">⚠ {m.clarification_question}</p>
            {m.ambiguous_terms?.filter((t: any) => !t.resolved).slice(0,1).map((t: any) => (
              <div key={t.term} className="flex flex-wrap gap-1.5">
                {Object.values(t.interpretations || {}).map((meaning: any) => (
                  <button key={meaning}
                    onClick={() => onClarify(m.clarification_term || t.term, meaning)}
                    className="text-xs bg-ink-800 border border-yellow-700/40 text-yellow-300 px-3 py-1.5 rounded-lg hover:border-brand-500 hover:text-brand-400 transition-colors">
                    {meaning}
                  </button>
                ))}
              </div>
            ))}
          </div>
        )}

        <span className="text-xs text-ink-700 px-1">
          {formatDistanceToNow(new Date(m.timestamp), { addSuffix: true })}
        </span>
      </div>
    </div>
  )
}
