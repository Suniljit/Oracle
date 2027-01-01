import { useChat } from '@ai-sdk/react'
import { DefaultChatTransport, type UIMessage } from 'ai'
import { useEffect, useRef, useState } from 'react'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import type { Status } from './api'

const transport = new DefaultChatTransport({
  api: '/api/chat',
  // The back end keeps the history, so only the new message is sent.
  prepareSendMessagesRequest: ({ id, messages, trigger }) => ({
    body: { id, trigger, messages: messages.slice(-1) },
  }),
})

const textOf = (message: UIMessage) =>
  message.parts.map((part) => (part.type === 'text' ? part.text : '')).join('')

function statusText(status: Status | null) {
  if (!status) return "Can't reach Oracle's back end. Is it running?"
  if (status.state === 'ready') return null
  if (status.error) return status.error
  if (status.state === 'downloading')
    return 'Downloading the model. This takes a while the first time; the terminal shows progress.'
  return 'Loading the model…'
}

type Props = {
  id: string
  initialMessages: UIMessage[]
  status: Status | null
  problem: string | null
  onSaved: () => void
}

export default function Chat({ id, initialMessages, status, problem, onSaved }: Props) {
  const [draft, setDraft] = useState('')
  const { messages, sendMessage, status: chatStatus, stop, error } = useChat({
    id,
    messages: initialMessages,
    transport,
    onFinish: onSaved,
  })
  const busy = chatStatus === 'submitted' || chatStatus === 'streaming'
  const ready = status?.state === 'ready'
  const notice = problem ?? statusText(status)
  const end = useRef<HTMLDivElement>(null)
  const following = useRef(true)

  useEffect(() => {
    if (following.current) end.current?.scrollIntoView()
  }, [messages, chatStatus])

  // The question is saved as soon as the answer starts, so list the chat then.
  useEffect(() => {
    if (chatStatus === 'streaming') onSaved()
  }, [chatStatus, onSaved])

  const send = () => {
    const text = draft.trim()
    if (!text || busy || !ready) return
    following.current = true
    setDraft('')
    sendMessage({ text })
  }

  return (
    <main className="flex min-w-0 flex-1 flex-col">
      <header className="border-b border-[#e4e7eb] px-6 py-3">
        <div className="flex min-h-11 items-center gap-2">
          <span className="font-semibold">{status?.model.split('/').pop() ?? 'Oracle'}</span>
          <span className="text-xs text-[#555c66]">Local</span>
        </div>
      </header>

      <div
        className="flex-1 overflow-y-auto"
        onScroll={(event) => {
          const box = event.currentTarget
          following.current = box.scrollHeight - box.scrollTop - box.clientHeight < 40
        }}
      >
        <div className="mx-auto flex max-w-[760px] flex-col gap-5 p-6">
          {messages.length === 0 && (
            <h1 className="pt-24 text-center text-2xl text-[#555c66]">Ask me anything.</h1>
          )}
          {messages.map((message) =>
            message.role === 'user' ? (
              <div
                key={message.id}
                className="max-w-[80%] self-end rounded-2xl bg-[#eef1f4] px-4 py-2.5 whitespace-pre-wrap wrap-anywhere"
              >
                {textOf(message)}
              </div>
            ) : (
              <div key={message.id} className="answer wrap-anywhere">
                <Markdown remarkPlugins={[remarkGfm]}>{textOf(message)}</Markdown>
              </div>
            ),
          )}
          {chatStatus === 'submitted' && <div className="text-[#555c66]">Thinking…</div>}
          {error && (
            <div role="alert" className="text-red-700">
              The answer failed. The terminal running Oracle says why.
            </div>
          )}
          <div ref={end} />
        </div>
      </div>

      <div className="mx-auto w-full max-w-[760px] px-6 pb-5">
        {notice && (
          <div role="status" className="pb-2 text-[#555c66]">
            {notice}
          </div>
        )}
        <form
          className="flex items-end gap-2 rounded-[18px] border border-[#c9ced4] p-2.5"
          onSubmit={(event) => {
            event.preventDefault()
            send()
          }}
        >
          <textarea
            aria-label="Message Oracle"
            placeholder="Message Oracle"
            rows={1}
            autoFocus
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
                event.preventDefault()
                send()
              }
            }}
            className="field-sizing-content max-h-48 min-h-11 min-w-0 flex-1 resize-none px-1.5 py-3 outline-none"
          />
          {busy ? (
            <button
              type="button"
              onClick={() => stop()}
              className="min-h-11 rounded-[10px] border border-[#c9ced4] px-5 font-semibold"
            >
              Stop
            </button>
          ) : (
            <button
              type="submit"
              disabled={!ready || !draft.trim()}
              className="min-h-11 rounded-[10px] bg-[#17191c] px-5 font-semibold text-white disabled:opacity-40"
            >
              Send
            </button>
          )}
        </form>
      </div>
    </main>
  )
}
