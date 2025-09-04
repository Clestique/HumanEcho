import { useEffect, useMemo, useRef, useState } from 'react'
import { createSession, sendChatMessage } from '../lib/api'

type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  text: string
  timestamp: number
}

export default function Chat() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [sessionId, setSessionId] = useState<number | null>(null)
  const [userId, setUserId] = useState<string>('demo-user')
  const [isSending, setIsSending] = useState(false)
  const listRef = useRef<HTMLDivElement | null>(null)

  const canSend = useMemo(() => input.trim().length > 0, [input])

  function appendMessage(role: ChatMessage['role'], text: string) {
    setMessages(prev => [
      ...prev,
      { id: crypto.randomUUID(), role, text, timestamp: Date.now() },
    ])
  }

  useEffect(() => {
    // hydrate from storage
    const savedUser = localStorage.getItem('clestique.userId')
    if (savedUser) setUserId(savedUser)
    const rawSession = localStorage.getItem('clestique.sessionId')
    if (rawSession) setSessionId(Number(rawSession))
  }, [])

  async function ensureSession(): Promise<number> {
    if (sessionId) return sessionId
    const res = await createSession(userId)
    setSessionId(res.session_id)
    localStorage.setItem('clestique.sessionId', String(res.session_id))
    return res.session_id
  }

  async function handleSend() {
    if (!canSend) return
    const userText = input.trim()
    setInput('')
    appendMessage('user', userText)
    setIsSending(true)
    try {
      const sid = await ensureSession()
      const resp = await sendChatMessage({ userId, message: userText, sessionId: sid })
      const reply = typeof resp.assistant_json?.text === 'string' ? resp.assistant_json.text : ''
      appendMessage('assistant', reply || '[no response]')
    } catch (err) {
      appendMessage('assistant', err instanceof Error ? `Error: ${err.message}` : 'Error sending message')
    } finally {
      setIsSending(false)
      queueMicrotask(() => {
        listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' })
      })
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'Enter') {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <section className="chat">
      <h2 className="page-title">Simple Chat</h2>
      <div ref={listRef} className="chat-list">
        {messages.length === 0 && (
          <div className="chat-empty">Start the conversation below.</div>
        )}
        {messages.map(m => (
          <div key={m.id} className={m.role === 'user' ? 'chat-bubble me' : 'chat-bubble bot'}>
            <div className="chat-meta">
              <span className="role">{m.role === 'user' ? 'You' : 'Clestique'}</span>
              <span className="time">{new Date(m.timestamp).toLocaleTimeString()}</span>
            </div>
            <div className="chat-text">{m.text}</div>
          </div>
        ))}
      </div>
      <div className="chat-input">
        <input
          type="text"
          placeholder="Type a message..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button onClick={handleSend} disabled={!canSend || isSending}>{isSending ? 'Sending...' : 'Send'}</button>
      </div>
    </section>
  )
}


