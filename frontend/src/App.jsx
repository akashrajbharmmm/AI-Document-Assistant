import { useEffect, useState } from 'react'
import { Menu, X } from 'lucide-react'

import { deleteDocument, listDocuments, uploadFile, uploadText } from './api'
import ChatPanel from './components/ChatPanel'
import Sidebar from './components/Sidebar'
import SummaryPanel from './components/SummaryPanel'
import UploadBox from './components/UploadBox'

export default function App() {
  const [docs, setDocs] = useState([])
  const [docsLoading, setDocsLoading] = useState(true)
  const [selectedId, setSelectedId] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(false)

  // Page load par ek naya session. Refresh par UI aur server history dono saath khali hote hain.
  const [sessionId] = useState(() => crypto.randomUUID())
  // Har document ke chat messages: { docId: [messages] }
  const [chats, setChats] = useState({})

  const setDocMessages = (docId, updater) =>
    setChats((prev) => ({ ...prev, [docId]: updater(prev[docId] || []) }))

  const selected = docs.find((d) => d.doc_id === selectedId) || null

  const refresh = () => listDocuments().then(setDocs)

  useEffect(() => {
    refresh()
      .catch((e) => setError(e.message))
      .finally(() => setDocsLoading(false))
  }, [])

  // Upload ke baad naya document apne aap select ho jata hai.
  // Return true/false taaki UploadBox ko pata chale input saaf karna hai ya nahi.
  async function handleUploadFile(file) {
    const ext = file.name.split('.').pop().toLowerCase()
    if (!['pdf', 'txt'].includes(ext)) {
      setError('Only PDF and TXT files are supported.')
      return false
    }
    return runUpload(() => uploadFile(file))
  }

  const handleUploadText = (text, name) => runUpload(() => uploadText(text, name))

  async function runUpload(action) {
    setError('')
    setUploading(true)
    try {
      const doc = await action()
      await refresh()
      setSelectedId(doc.doc_id)
      return true
    } catch (e) {
      setError(e.message)
      return false
    } finally {
      setUploading(false)
    }
  }

  async function handleDelete(doc) {
    if (!window.confirm(`Delete "${doc.name}"? This cannot be undone.`)) return
    try {
      await deleteDocument(doc.doc_id)
      setChats((prev) => {
        const next = { ...prev }
        delete next[doc.doc_id]
        return next
      })
      if (doc.doc_id === selectedId) setSelectedId(null)
      await refresh()
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <div className="flex h-screen bg-gray-50 text-gray-900">
      <Sidebar
        docs={docs}
        loading={docsLoading}
        selectedId={selectedId}
        onSelect={(id) => {
          setSelectedId(id)
          setSidebarOpen(false)
        }}
        onDelete={handleDelete}
        onNew={() => {
          setSelectedId(null)
          setSidebarOpen(false)
        }}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="flex min-w-0 flex-1 flex-col">
        {/* Mobile top bar */}
        <div className="flex items-center gap-3 border-b border-gray-200 bg-white px-4 py-3 md:hidden">
          <button onClick={() => setSidebarOpen(true)} className="rounded p-1 text-gray-600 hover:bg-gray-100">
            <Menu size={20} />
          </button>
          <span className="truncate text-sm font-semibold">{selected ? selected.name : 'Doc Assistant'}</span>
        </div>

        {error && (
          <div className="mx-4 mt-4 flex items-start justify-between gap-3 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <span>{error}</span>
            <button onClick={() => setError('')} className="shrink-0 text-red-400 hover:text-red-600">
              <X size={16} />
            </button>
          </div>
        )}

        <div className="flex-1 overflow-y-auto p-4 md:p-8">
          {!selected ? (
            <div className="mx-auto flex max-w-xl flex-col items-center pt-6 md:pt-16">
              <h2 className="text-2xl font-semibold">Chat with your documents</h2>
              <p className="mb-6 mt-2 text-center text-sm text-gray-500">
                Upload a PDF or TXT file, or paste text. Then get a summary and ask questions.
              </p>
              <UploadBox
                onUploadFile={handleUploadFile}
                onUploadText={handleUploadText}
                loading={uploading}
              />
            </div>
          ) : (
            <div className="mx-auto max-w-3xl space-y-4">
              <div className="rounded-2xl border border-gray-200 bg-white p-5">
                <h2 className="break-words text-xl font-semibold">{selected.name}</h2>
                <div className="mt-3 flex flex-wrap gap-2 text-xs text-gray-600">
                  <Stat label="Pages" value={selected.pages} />
                  <Stat label="Words" value={selected.words} />
                  <Stat label="Characters" value={selected.characters} />
                  <Stat label="Chunks" value={selected.chunks} />
                </div>
              </div>

              <SummaryPanel
                key={`summary-${selected.doc_id}`}
                doc={selected}
                onSaved={() => refresh().catch(() => {})}
              />
              <ChatPanel
                key={`chat-${selected.doc_id}`}
                doc={selected}
                sessionId={sessionId}
                messages={chats[selected.doc_id] || []}
                setMessages={(updater) => setDocMessages(selected.doc_id, updater)}
              />
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

function Stat({ label, value }) {
  return (
    <span className="rounded-full bg-gray-100 px-3 py-1">
      {label}: <b className="text-gray-900">{value?.toLocaleString()}</b>
    </span>
  )
}