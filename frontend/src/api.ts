import type { UIMessage } from 'ai'

export type Conversation = { id: string; title: string }
export type Status = { model: string; state: string; error: string | null }

async function request(path: string, init?: RequestInit): Promise<Response> {
  const response = await fetch(`/api${path}`, init)
  if (!response.ok) throw new Error(`Oracle's back end answered ${response.status}.`)
  return response
}

export const getStatus = async (): Promise<Status> => (await request('/status')).json()

export const listConversations = async (): Promise<Conversation[]> =>
  (await request('/conversations')).json()

export const getMessages = async (id: string): Promise<UIMessage[]> =>
  (await request(`/conversations/${id}`)).json()

export const deleteConversation = (id: string) =>
  request(`/conversations/${id}`, { method: 'DELETE' })
