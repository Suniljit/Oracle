import type { UIMessage } from 'ai'
import { useCallback, useEffect, useState } from 'react'
import * as api from './api'
import Chat from './Chat'

type Open = { id: string; messages: UIMessage[] }

const newChat = (): Open => ({ id: crypto.randomUUID(), messages: [] })

export default function App() {
  const [conversations, setConversations] = useState<api.Conversation[]>([])
  const [open, setOpen] = useState<Open>(newChat)
  const [status, setStatus] = useState<api.Status | null>(null)
  const [problem, setProblem] = useState<string | null>(null)

  const report = useCallback((error: Error) => setProblem(error.message), [])

  const refresh = useCallback(() => {
    api.listConversations().then(setConversations).catch(report)
  }, [report])

  // Follows the model until it is ready, and again if the back end goes away.
  useEffect(() => {
    let timer: number
    let stopped = false
    const poll = async () => {
      const next = await api.getStatus().catch(() => null)
      if (stopped) return
      setStatus(next)
      if (next) refresh()
      if (next?.state !== 'ready') timer = window.setTimeout(poll, 2000)
    }
    poll()
    return () => {
      stopped = true
      window.clearTimeout(timer)
    }
  }, [refresh])

  const show = (id: string) =>
    api
      .getMessages(id)
      .then((messages) => {
        setProblem(null)
        setOpen({ id, messages })
      })
      .catch(report)

  const remove = async ({ id, title }: api.Conversation) => {
    if (!window.confirm(`Delete "${title}"?`)) return
    await api.deleteConversation(id).catch(report)
    if (id === open.id) setOpen(newChat())
    refresh()
  }

  return (
    <div className="flex h-dvh bg-white">
      <nav
        aria-label="Conversations"
        className="flex w-62 shrink-0 flex-col gap-1 bg-[#f4f5f6] px-3 py-4 max-sm:w-44"
      >
        <div className="px-2.5 pb-2 text-lg font-bold">Oracle</div>
        <button
          onClick={() => setOpen(newChat())}
          className="min-h-11 rounded-[10px] border border-[#c9ced4] bg-white px-3 text-left font-semibold"
        >
          New chat
        </button>
        <ul className="mt-3 flex min-h-0 flex-col gap-1 overflow-y-auto">
          {conversations.map((conversation) => (
            <li
              key={conversation.id}
              className={`group flex shrink-0 items-center rounded-lg ${
                conversation.id === open.id ? 'bg-[#e4e7eb]' : ''
              }`}
            >
              <button
                onClick={() => show(conversation.id)}
                className="min-h-11 min-w-0 flex-1 truncate px-2.5 text-left"
              >
                {conversation.title}
              </button>
              <button
                onClick={() => remove(conversation)}
                aria-label={`Delete ${conversation.title}`}
                className="min-h-11 px-3 text-[#555c66] opacity-0 group-hover:opacity-100 focus:opacity-100"
              >
                ✕
              </button>
            </li>
          ))}
        </ul>
      </nav>
      <Chat
        key={open.id}
        id={open.id}
        initialMessages={open.messages}
        status={status}
        problem={problem}
        onSaved={refresh}
      />
    </div>
  )
}
