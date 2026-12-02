import { useEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import { AlertCircle, Loader2, Send, Trash2 } from 'lucide-react'

import { clearChat, sendChat } from '../api'
import ExplainBox from './ExplainBox'

const SUGGESTIONS = ['What is this document about?', 'List the main points', 'Summarize it in 3 lines']

const uid = () => crypto.randomUUID()

export default function ChatPanel({ doc, sessionId, messages, setMessages }) {
  const [input, setInput] = useState('')
  const [sending, setSending] = useState(false)
  const scrollRef = useRef(null)

  // Naya message aane par chat box ko neeche scroll karo
  useEffect(() => {
    const el = scrollRef.current
    if (el) el.scrollTop = el.scrollHeight
  }, [messages.length, sending])

  async function ask(text, addUser = true) {
    const q = text.trim()
    if (!q || sending) return
    if (addUser) setMessages((m) => [...m, { id: uid(), role: 'user', content: q }])
    setInput('')
    setSending(true)
    try {
      const res = await sendChat(doc.doc_id, sessionId, q)
      setMessages((m) => [
        ...m,
        { id: uid(), role: 'assistant', content: res.answer, sources: res.sources, question: q },
      ])
    } catch (e) {
      // Fail hone par backend history mein kuch save nahi karta, to retry safe hai
      setMessages((m) => [...m, { id: uid(), role: 'assistant', error: e.message, question: q }])
    } finally {
      setSending(false)
    }
  }

  function retry(msg) {
    setMessages((m) => m.filter((x) => x.id !== msg.id))
    ask(msg.question, false)
  }

  async function handleClear() {
    try {
      await clearChat(doc.doc_id, sessionId)
    } catch {
      /* server pe history nahi thi to bhi UI saaf kar do */
    }
    setMessages(() => [])
  }

  function onKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      ask(input)
    }
  }

  return (
    <section className="flex flex-col rounded-2xl border border-gray-200 bg-white">
      <div className="flex items-center justify-between border-b border-gray-100 p-5">
        <h2 className="text-lg font-semibold">Chat</h2>
        {messages.length > 0 && (
          <button
            onClick={handleClear}
            disabled={sending}
            className="flex items-center gap-1.5 rounded-lg border border-gray-300 px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            <Trash2 size={14} /> Clear chat
          </button>
        )}
      </div>

      <div ref={scrollRef} className="max-h-[60vh] min-h-[220px] space-y-4 overflow-y-auto p-5">
        {messages.length === 0 && !sending && (
          <div className="flex flex-col items-center py-6 text-center">
            <p className="mb-3 text-sm text-gray-500">Ask anything about this document.</p>
            <div className="flex flex-wrap justify-center gap-2">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => ask(s)}
                  className="rounded-full border border-gray-300 px-3 py-1.5 text-xs text-gray-700 hover:border-indigo-400 hover:text-indigo-700"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m) => (
          <Message key={m.id} msg={m} docId={doc.doc_id} onRetry={() => retry(m)} />
        ))}

        {sending && (
          <div className="flex items-center gap-2 text-sm text-gray-500">
            <Loader2 size={16} className="animate-spin" /> Thinking...
          </div>
        )}
      </div>

      <div className="border-t border-gray-100 p-4">
        <div className="flex items-end gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKeyDown}
            rows={1}
            placeholder="Ask a question about this document..."
            className="max-h-32 min-h-[42px] flex-1 resize-none rounded-xl border border-gray-300 px-3 py-2.5 text-sm outline-none focus:border-indigo-500"
          />
          <button
            onClick={() => ask(input)}
            disabled={sending || !input.trim()}
            className="flex h-[42px] w-[42px] shrink-0 items-center justify-center rounded-xl bg-indigo-600 text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
            title="Send"
          >
            <Send size={16} />
          </button>
        </div>
        <p className="mt-1.5 text-xs text-gray-400">Enter to send, Shift + Enter for a new line</p>
      </div>
    </section>
  )
}

function Message({ msg, docId, onRetry }) {
  if (msg.role === 'user') {
    return (
      <div className="flex justify-end">
        <div className="max-w-[85%] whitespace-pre-wrap rounded-2xl rounded-br-sm bg-indigo-600 px-4 py-2.5 text-sm text-white">
          {msg.content}
        </div>
      </div>
    )
  }

  if (msg.error) {
    return (
      <div className="flex max-w-[85%] items-start gap-2 rounded-2xl rounded-bl-sm border border-red-200 bg-red-50 px-4 py-2.5 text-sm text-red-700">
        <AlertCircle size={16} className="mt-0.5 shrink-0" />
        <div>
          {msg.error}{' '}
          <button onClick={onRetry} className="font-medium underline">
            Retry
          </button>
        </div>
      </div>
    )
  }

  const hasSources = msg.sources?.length > 0

  return (
    <div className="max-w-[92%]">
      <div className="rounded-2xl rounded-bl-sm bg-gray-100 px-4 py-3 text-sm text-gray-800">
        <div className="[&_ol]:list-decimal [&_ol]:pl-5 [&_p:not(:last-child)]:mb-2 [&_ul]:list-disc [&_ul]:pl-5">
          <ReactMarkdown>{msg.content}</ReactMarkdown>
        </div>

        {hasSources && (
          <details className="mt-3 text-xs">
            <summary className="cursor-pointer text-gray-500 hover:text-gray-700">
              Sources ({msg.sources.length})
            </summary>
            <ul className="mt-2 space-y-2">
              {msg.sources.map((s, i) => (
                <li key={i} className="rounded-lg border border-gray-200 bg-white p-2">
                  <p className="font-medium text-gray-700">
                    {s.source} · Page {s.page}
                  </p>
                  <p className="mt-1 text-gray-500">{s.snippet}...</p>
                </li>
              ))}
            </ul>
          </details>
        )}
      </div>

      {/* "Not found" answer mein sources khali hote hain, wahan Explain ki zaroorat nahi */}
      {hasSources && <ExplainBox docId={docId} question={msg.question} answer={msg.content} />}
    </div>
  )
}