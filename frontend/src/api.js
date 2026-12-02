// Saari backend calls yahin hain. Vite proxy /api ko localhost:8000 par bhejta hai.

async function request(url, options = {}) {
  let res
  try {
    res = await fetch(url, options)
  } catch {
    throw new Error('Cannot reach the server. Is the backend running?')
  }

  if (!res.ok) {
    let message = `Request failed (${res.status})`
    try {
      const data = await res.json()
      // FastAPI: HTTPException -> string, validation error -> list
      if (typeof data.detail === 'string') message = data.detail
      else if (Array.isArray(data.detail)) message = data.detail.map((d) => d.msg).join(', ')
    } catch {
      /* response JSON nahi tha, default message rehne do */
    }
    throw new Error(message)
  }
  return res.json()
}

const jsonPost = (url, body) =>
  request(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })

export const getHealth = () => request('/api/health')

export const listDocuments = () => request('/api/documents')

export const uploadFile = (file) => {
  const form = new FormData()
  form.append('file', file) // FormData ke saath Content-Type khud mat set karo
  return request('/api/documents/upload', { method: 'POST', body: form })
}

export const uploadText = (text, name = 'pasted_text') =>
  jsonPost('/api/documents/text', { text, name })

export const deleteDocument = (docId) =>
  request(`/api/documents/${docId}`, { method: 'DELETE' })

export const getSummary = (docId, fresh = false) =>
  request(`/api/documents/${docId}/summary?fresh=${fresh}`, { method: 'POST' })

export const sendChat = (docId, sessionId, question) =>
  jsonPost('/api/chat', { doc_id: docId, session_id: sessionId, question })

export const explainAnswer = (docId, question, answer, level) =>
  jsonPost('/api/explain', { doc_id: docId, question, answer, level })

export const clearChat = (docId, sessionId) =>
  request(`/api/chat/${docId}/${sessionId}`, { method: 'DELETE' })