import { useRef, useState } from 'react'
import { Loader2, Upload } from 'lucide-react'

export default function UploadBox({ onUploadFile, onUploadText, loading }) {
  const [tab, setTab] = useState('file')
  const [dragging, setDragging] = useState(false)
  const [text, setText] = useState('')
  const [name, setName] = useState('')
  const inputRef = useRef(null)

  async function handleFile(file) {
    if (file) await onUploadFile(file)
    if (inputRef.current) inputRef.current.value = '' // same file dobara choose ho sake
  }

  async function submitText() {
    const ok = await onUploadText(text, name.trim() || 'pasted_text')
    if (ok) {
      setText('')
      setName('')
    }
  }

  const tabClass = (t) =>
    `flex-1 rounded-md px-3 py-1.5 text-sm font-medium ${
      tab === t ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700'
    }`

  return (
    <div className="w-full max-w-xl rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
      <div className="mb-4 flex gap-1 rounded-lg bg-gray-100 p-1">
        <button className={tabClass('file')} onClick={() => setTab('file')}>
          Upload file
        </button>
        <button className={tabClass('text')} onClick={() => setTab('text')}>
          Paste text
        </button>
      </div>

      {tab === 'file' ? (
        <label
          onDragOver={(e) => {
            e.preventDefault()
            setDragging(true)
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault()
            setDragging(false)
            if (!loading) handleFile(e.dataTransfer.files[0])
          }}
          className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-4 py-10 text-center ${
            dragging ? 'border-indigo-500 bg-indigo-50' : 'border-gray-300 hover:border-indigo-400'
          } ${loading ? 'pointer-events-none opacity-60' : ''}`}
        >
          {loading ? (
            <>
              <Loader2 className="animate-spin text-indigo-600" size={28} />
              <p className="mt-3 text-sm font-medium text-gray-700">Reading and indexing your document...</p>
              <p className="text-xs text-gray-400">This can take a few seconds.</p>
            </>
          ) : (
            <>
              <Upload className="text-indigo-600" size={28} />
              <p className="mt-3 text-sm font-medium text-gray-700">
                Click to choose a file or drag it here
              </p>
              <p className="text-xs text-gray-400">PDF or TXT, up to 20 MB</p>
            </>
          )}
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.txt"
            className="hidden"
            disabled={loading}
            onChange={(e) => handleFile(e.target.files[0])}
          />
        </label>
      ) : (
        <div className="space-y-3">
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Document name (optional)"
            className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-indigo-500"
          />
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={8}
            placeholder="Paste your text here..."
            className="w-full resize-none rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-indigo-500"
          />
          <button
            onClick={submitText}
            disabled={loading || !text.trim()}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading && <Loader2 size={16} className="animate-spin" />}
            {loading ? 'Indexing...' : 'Use this text'}
          </button>
        </div>
      )}
    </div>
  )
}