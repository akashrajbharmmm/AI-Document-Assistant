import { useState } from 'react'
import { Lightbulb, Loader2 } from 'lucide-react'

import { explainAnswer } from '../api'

const LEVELS = [
  { id: 'beginner', label: 'Beginner' },
  { id: 'intermediate', label: 'Intermediate' },
  { id: 'technical', label: 'Technical' },
]

export default function ExplainBox({ docId, question, answer }) {
  const [open, setOpen] = useState(false)
  const [level, setLevel] = useState('beginner')
  const [results, setResults] = useState({}) // level -> explanation (cache)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function load(lv) {
    setLevel(lv)
    setError('')
    if (results[lv]) return // pehle se aa chuka hai, LLM call nahi
    setLoading(true)
    try {
      const data = await explainAnswer(docId, question, answer, lv)
      setResults((prev) => ({ ...prev, [lv]: data }))
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  function toggle() {
    const next = !open
    setOpen(next)
    if (next && !results[level] && !loading) load(level)
  }

  const result = results[level]

  return (
    <div className="mt-3">
      <button
        onClick={toggle}
        className="flex items-center gap-1.5 rounded-full border border-amber-200 bg-amber-50 px-3 py-1 text-xs font-medium text-amber-700 hover:bg-amber-100"
      >
        <Lightbulb size={13} /> {open ? 'Hide explanation' : 'Explain'}
      </button>

      {open && (
        <div className="mt-3 rounded-xl border border-amber-200 bg-amber-50/50 p-4">
          <div className="mb-3 inline-flex gap-1 rounded-lg bg-white p-1 shadow-sm">
            {LEVELS.map((l) => (
              <button
                key={l.id}
                disabled={loading}
                onClick={() => load(l.id)}
                className={`rounded-md px-3 py-1 text-xs font-medium disabled:cursor-not-allowed ${
                  level === l.id ? 'bg-amber-500 text-white' : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                {l.label}
              </button>
            ))}
          </div>

          {loading && (
            <div className="flex items-center gap-2 py-2 text-sm text-gray-600">
              <Loader2 size={16} className="animate-spin" /> Explaining...
            </div>
          )}

          {error && (
            <p className="text-sm text-red-600">
              {error}{' '}
              <button onClick={() => load(level)} className="font-medium underline">
                Retry
              </button>
            </p>
          )}

          {result && !loading && (
            <div className="space-y-4 text-sm text-gray-700">
              <p className="whitespace-pre-line leading-relaxed">{result.simple_explanation}</p>

              <Part title="Real-world example">
                <p className="whitespace-pre-line">{result.real_world_example}</p>
              </Part>

              {result.difficult_terms?.length > 0 && (
                <Part title="Difficult terms">
                  <ul className="space-y-1">
                    {result.difficult_terms.map((t, i) => (
                      <li key={i}>
                        <b className="text-gray-900">{t.term}:</b> {t.meaning}
                      </li>
                    ))}
                  </ul>
                </Part>
              )}

              {result.step_by_step?.length > 0 && (
                <Part title="Step by step">
                  <ol className="list-decimal space-y-1 pl-5">
                    {result.step_by_step.map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ol>
                </Part>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function Part({ title, children }) {
  return (
    <div>
      <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-amber-700">{title}</p>
      {children}
    </div>
  )
}