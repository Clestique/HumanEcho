export type CreateSessionResponse = {
  session_id: number
}

export type ChatResponse = {
  session_id: number
  assistant_json: { [key: string]: unknown; text?: string }
  summary_updated: boolean
}

const DEFAULT_API_URL = 'http://localhost:8000'
export const API_URL: string = (import.meta as any).env?.VITE_API_URL || DEFAULT_API_URL

async function requestJson<T>(path: string, init: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init.headers || {}) },
    ...init,
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`HTTP ${res.status} ${res.statusText} for ${path}: ${text}`)
  }
  return (await res.json()) as T
}

export async function createSession(userId: string): Promise<CreateSessionResponse> {
  return requestJson<CreateSessionResponse>(`/v1/sessions/`, {
    method: 'POST',
    body: JSON.stringify({ user_id: userId }),
  })
}

export async function sendChatMessage(params: {
  userId: string
  message: string
  sessionId?: number | null
}): Promise<ChatResponse> {
  return requestJson<ChatResponse>(`/v1/chat/send`, {
    method: 'POST',
    body: JSON.stringify({
      user_id: params.userId,
      message: params.message,
      session_id: params.sessionId ?? undefined,
    }),
  })
}


