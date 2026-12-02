import { FileText, Plus, Trash2, X } from 'lucide-react'

export default function Sidebar({
  docs,
  loading,
  selectedId,
  onSelect,
  onDelete,
  onNew,
  open,
  onClose,
}) {
  return (
    <>
      {/* Mobile par sidebar ke peeche dark overlay */}
      {open && <div className="fixed inset-0 z-20 bg-black/30 md:hidden" onClick={onClose} />}

      <aside
        className={`fixed inset-y-0 left-0 z-30 flex w-72 flex-col border-r border-gray-200 bg-white transition-transform md:static md:translate-x-0 ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between px-4 py-4">
          <h1 className="text-lg font-semibold text-gray-900">Doc Assistant</h1>
          <button onClick={onClose} className="rounded p-1 text-gray-500 hover:bg-gray-100 md:hidden">
            <X size={18} />
          </button>
        </div>

        <div className="px-3">
          <button
            onClick={onNew}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-sm font-medium text-white hover:bg-indigo-700"
          >
            <Plus size={16} /> New document
          </button>
        </div>

        <p className="px-4 pb-1 pt-5 text-xs font-medium uppercase tracking-wide text-gray-400">
          Your documents
        </p>

        <ul className="flex-1 space-y-1 overflow-y-auto px-2 pb-4">
          {loading && <li className="px-2 py-3 text-sm text-gray-400">Loading...</li>}
          {!loading && docs.length === 0 && (
            <li className="px-2 py-3 text-sm text-gray-400">No documents yet.</li>
          )}
          {docs.map((d) => (
            <li key={d.doc_id}>
              <div
                onClick={() => onSelect(d.doc_id)}
                className={`group flex cursor-pointer items-center gap-2 rounded-lg px-2 py-2 text-sm ${
                  d.doc_id === selectedId
                    ? 'bg-indigo-50 text-indigo-700'
                    : 'text-gray-700 hover:bg-gray-100'
                }`}
              >
                <FileText size={16} className="shrink-0" />
                <div className="min-w-0 flex-1">
                  <p className="truncate font-medium">{d.name}</p>
                  <p className="text-xs text-gray-400">
                    {d.pages} page{d.pages === 1 ? '' : 's'} · {d.words} words
                  </p>
                </div>
                <button
                  title="Delete"
                  onClick={(e) => {
                    e.stopPropagation() // delete dabane par document select na ho
                    onDelete(d)
                  }}
                  className="rounded p-1 text-gray-400 opacity-100 hover:bg-red-50 hover:text-red-600 md:opacity-0 md:group-hover:opacity-100"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </li>
          ))}
        </ul>
      </aside>
    </>
  )
}