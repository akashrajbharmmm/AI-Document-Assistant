import { useState } from 'react'
import { ChevronDown, Loader2, RefreshCw, Sparkles } from 'lucide-react'

import { getSummary } from '../api'

export default function SummaryPanel({ doc, onSaved }) {
  // doc.summary backend se aati hai (null agar abhi tak nahi bani)
  const [summary, setSummary] = useState(doc.summary)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [open, setOpen] = useState(true)

  async function generate(fresh) {
    setError('')
    setLoading(true)
    try {
      const result = await getSummary(doc.doc_id, fresh)
      setSummary(result)
      onSaved?.() // document list refresh, taaki saved summary list mein aa jaye
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="rounded-2xl border border-gray-200 bg-white">
      <div className="flex items-center justify-between gap-3 p-5">
        <button
          onClick={() => setOpen(!open)}
          className="flex items-center gap-2 text-left text-lg font-semibold"
        >
          <ChevronDown size={18} className={`transition-transform ${open ? '' : '-rotate-90'}`} />
          Summary
        </button>

        {summary && (
          <button
            onClick={() => generate(true)}
            disabled={loading}
            className="flex items-center gap-1.5 rounded-lg border border-gray-300 px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
          >
            <RefreshCw size={14} className={loading ? 'animate-spin' : ''} />
            Generate fresh summary
          </button>
        )}
      </div>

      {open && (
        <div className="border-t border-gray-100 p-5">
          {error && (
            <div className="mb-4 flex items-center justify-between gap-3 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
              <span>{error}</span>
              <button
                onClick={() => generate(!!summary)}
                className="shrink-0 font-medium underline hover:text-red-900"
              >
                Retry
              </button>
            </div>
          )}

          {!summary && !loading && (
            <div className="flex flex-col items-center py-6 text-center">
              <p className="mb-4 text-sm text-gray-500">
                Get an overview, key points, takeaways and definitions of this document.
              </p>
              <button
                onClick={() => generate(false)}
                className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700"
              >
                <Sparkles size={16} /> Generate summary
              </button>
            </div>
          )}

          {loading && !summary && (
            <div className="flex flex-col items-center py-8 text-center">
              <Loader2 className="animate-spin text-indigo-600" size={28} />
              <p className="mt-3 text-sm font-medium text-gray-700">Summarizing your document...</p>
              <p className="text-xs text-gray-400">Large documents can take up to a minute.</p>
            </div>
          )}

          {summary && (
            <div className={`space-y-6 ${loading ? 'opacity-50' : ''}`}>
              <Block title="Overview">
                <p className="whitespace-pre-line text-sm leading-relaxed text-gray-700">
                  {summary.overview}
                </p>
              </Block>

              <Block title="Important points">
                <BulletList items={summary.important_points} />
              </Block>

              <Block title="Key takeaways">
                <BulletList items={summary.key_takeaways} />
              </Block>

              {summary.definitions?.length > 0 && (
                <Block title="Definitions">
                  <dl className="space-y-2">
                    {summary.definitions.map((d, i) => (
                      <div key={i} className="rounded-lg bg-gray-50 px-3 py-2 text-sm">
                        <dt className="font-medium text-gray-900">{d.term}</dt>
                        <dd className="text-gray-600">{d.meaning}</dd>
                      </div>
                    ))}
                  </dl>
                </Block>
              )}

              {summary.sections?.length > 0 && (
                <Block title="Section-wise summary">
                  <div className="space-y-2">
                    {summary.sections.map((s, i) => (
                      <div key={i} className="rounded-lg border border-gray-200 px-3 py-2 text-sm">
                        <p className="font-medium text-gray-900">{s.title}</p>
                        <p className="text-gray-600">{s.summary}</p>
                      </div>
                    ))}
                  </div>
                </Block>
              )}
            </div>
          )}
        </div>
      )}
    </section>
  )
}

function Block({ title, children }) {
  return (
    <div>
      <h3 className="mb-2 text-xs font-semibold uppercase tracking-wide text-gray-400">{title}</h3>
      {children}
    </div>
  )
}

function BulletList({ items }) {
  return (
    <ul className="space-y-1.5">
      {items.map((item, i) => (
        <li key={i} className="flex gap-2 text-sm text-gray-700">
          <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-indigo-500" />
          <span>{item}</span>
        </li>
      ))}
    </ul>
  )
}