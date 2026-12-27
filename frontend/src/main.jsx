import { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

const TOPICS = [
  ['Fixed Deposits', 'What is the minimum FD deposit?'],
  ['Payments & UPI', 'When is a failed UPI transaction reversed?'],
  ['Credit Cards', 'What are the Neo credit card fees?'],
  ['Savings', 'Is the savings account zero balance?'],
  ['Personal Loans', 'What is the loan foreclosure charge?'],
  ['KYC & Security', 'What are the Video KYC hours?'],
]

function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const end = useRef(null)
  useEffect(() => { end.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, busy])

  async function send(text) {
    const question = text.trim()
    if (!question || busy) return
    const history = messages.filter(m => m.role === 'user').map(m => m.text).slice(-5)
    setMessages(m => [...m, { role: 'user', text: question }])
    setInput(''); setError(''); setBusy(true)
    try {
      const res = await fetch('/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, history }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Invalid question')
      setMessages(m => [...m, { role: 'bot', text: data.answer, ...data }])
    } catch (e) {
      setError(e.message)
    } finally { setBusy(false) }
  }

  return (
    <main>
      <header>
        <b>FinBase Support</b>
        <button onClick={() => { setMessages([]); setError('') }} disabled={busy}>New chat</button>
      </header>
      <section aria-live="polite">
        {!messages.length && (
          <div className="welcome">
            <h1>How can we help?</h1>
            <p>Answers come from FinBase policy documents, with sources.</p>
            <div className="topics">
              {TOPICS.map(([title, q]) => <button key={title} onClick={() => send(q)}><b>{title}</b><span>{q}</span></button>)}
            </div>
          </div>
        )}
        {messages.map((m, i) => (
          <article key={i} className={m.role + (m.grounded === false ? ' missing' : '')}>
            {m.mode === 'extract' && m.grounded && <small>No AI key set: showing the closest policy passage.</small>}
            <div>{m.text}</div>
            {m.sources?.map(s => (
              <details key={s.n}>
                <summary>[{s.n}] {s.category} · {s.section} · {s.source}, p. {s.page}</summary>
                <blockquote>{s.text}</blockquote>
              </details>
            ))}
          </article>
        ))}
        {busy && <article className="bot">Searching the documents…</article>}
        {error && <p className="error" role="alert">{error}</p>}
        <div ref={end} />
      </section>
      <form onSubmit={e => { e.preventDefault(); send(input) }}>
        <input value={input} onChange={e => setInput(e.target.value)} maxLength={500}
          placeholder="Ask your question…" aria-label="Your question" />
        <button disabled={busy || !input.trim()}>Send</button>
      </form>
    </main>
  )
}

createRoot(document.getElementById('root')).render(<App />)
