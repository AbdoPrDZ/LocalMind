import { useState, useEffect, useRef } from 'react'
import Sidebar from './components/Sidebar'
import SettingsModal from './components/SettingsModal'
import Messages from './components/Messages'
import EmptyState from './components/EmptyState'
import Pages from './components/Pages'
import * as api from './api'

const API = '/api'

export default function App() {
  const [chats, setChats] = useState([])
  const [activeChat, setActiveChat] = useState(null)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [streaming, setStreaming] = useState(false)
  const [settings, setSettings] = useState(null)
  const [loading, setLoading] = useState(false)
  const [question, setQuestion] = useState(null)
  const [questionAnswer, setQuestionAnswer] = useState('')
  const [showQuestion, setShowQuestion] = useState(false)
  const [showSettings, setShowSettings] = useState(false)
  const [usageData, setUsageData] = useState(null)
  const [pages, setPages] = useState([])
  const [activeView, setActiveView] = useState('chat')
  const messagesEndRef = useRef(null)

  useEffect(() => { loadInitial() }, [])
  useEffect(() => { messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, streaming])
  useEffect(() => { if (activeChat) messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [activeChat])

  async function loadInitial() {
    await api.fetchSettings(setSettings)
    const chatsData = await api.fetchChats()
    if (chatsData) setChats(chatsData)
    const pagesData = await api.fetchPages()
    if (pagesData) setPages(pagesData)
  }

  async function createChat() {
    setLoading(true)
    try {
      const chat = await api.createChat()
      if (chat) {
        setChats([chat, ...chats])
        openChat(chat)
      }
    } catch (e) { console.error(e) }
    finally { setLoading(false) }
  }

  async function openChat(chat) {
    setActiveChat(chat)
    setMessages(chat.history || [])
    setQuestion(null)
    setShowQuestion(false)
    setUsageData(null)
    try {
      const data = await api.fetchChats(chat.id)
      if (data) setMessages(data)
      const usage = await api.fetchUsage(chat.id)
      if (usage) setUsageData(usage)
    } catch (e) { console.error(e) }
  }

  async function switchModel(provProvider, provModel) {
    try {
      const data = await api.switchModel(provProvider, provModel)
      setSettings(data)
      setShowSettings(false)
    } catch (e) { alert('Failed: ' + (e.detail || 'Unknown error')) }
  }

  async function handleCreatePage(name) {
    const result = await api.createPage(name, `<h1>${name}</h1>\n<p>Page created.</p>`)
    if (result) {
      setPages([...pages, result])
    }
  }

  async function handleSelectPage(name) {
    const page = await api.getPage(name)
    if (page) {
      setActiveView('page')
      setMessages([{ role: 'assistant', content: page.content }])
    }
  }

  async function sendMessage() {
    if (!input.trim() || !activeChat || streaming) return
    const text = input.trim()
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: text }])
    setStreaming(true)
    try {
      const response = await fetch(`${API}/chats/${activeChat.id}/messages`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'LLM call failed')
      setMessages(prev => [...prev, { role: 'assistant', content: data.answer }])
      setChats(prev => prev.map(c => c.id === activeChat.id ? { ...c, title: data.title } : c))
      await api.fetchQuestions(activeChat.id, setQuestion, setShowQuestion)
      const usage = await api.fetchUsage(activeChat.id)
      if (usage) setUsageData(usage)
    } catch (e) {
      console.error(e)
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${e.message}` }])
    } finally { setStreaming(false) }
  }

  async function sendStreamMessage() {
    if (!input.trim() || !activeChat || streaming) return
    const text = input.trim()
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: text }])
    setStreaming(true)
    try {
      const res = await fetch(`${API}/chats/${activeChat.id}/messages/stream`, {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'text/event-stream' },
        body: JSON.stringify({ message: text }),
      })
      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let fullText = ''
      let title = null
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const chunk = decoder.decode(value)
        const lines = chunk.split('\n')
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const payload = JSON.parse(line.slice(6))
              if (payload.chunk) {
                fullText += payload.chunk
                setMessages(prev => {
                  const msgs = [...prev]
                  const last = msgs[msgs.length - 1]
                  if (last && last.role === 'assistant') return [...msgs.slice(0, -1), { ...last, content: fullText }]
                  return [...msgs, { role: 'assistant', content: fullText }]
                })
              }
              if (payload.done) title = payload.title
            } catch (e) { /* ignore */ }
          }
        }
      }
      setChats(prev => prev.map(c => c.id === activeChat.id ? { ...c, title } : c))
      await api.fetchQuestions(activeChat.id, setQuestion, setShowQuestion)
      const usage = await api.fetchUsage(activeChat.id)
      if (usage) setUsageData(usage)
    } catch (e) {
      console.error(e)
      setMessages(prev => [...prev, { role: 'assistant', content: `Error: ${e.message}` }])
    } finally { setStreaming(false) }
  }

  async function answerQuestion() {
    if (!question || !questionAnswer.trim()) return
    try {
      const ok = await api.answerQuestion(question.chat_id, question.id, questionAnswer)
      if (ok) {
        setShowQuestion(false)
        setQuestionAnswer('')
        if (activeChat) {
          const data = await api.sendMessageAPI(activeChat.id, questionAnswer)
          setMessages(prev => [...prev, { role: 'assistant', content: data.answer }])
        }
      }
    } catch (e) { console.error(e) }
  }

  async function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      if (e.nativeEvent.isComposing) return
      streaming ? sendStreamMessage() : sendMessage()
    }
  }

  return (
    <div className="app">
      <Sidebar
        chats={chats}
        activeChat={activeChat}
        onOpenChat={openChat}
        onCreateChat={createChat}
        activeView={activeView}
        setActiveView={setActiveView}
        pages={pages}
        onSelectPage={handleSelectPage}
      />
      <main className="chat-area">
        {activeView === 'page' ? (
          <Pages
            pages={pages}
            onSelect={handleSelectPage}
            onCreate={handleCreatePage}
          />
        ) : !activeChat ? (
          <>
            <div className="chat-area-header">
              <SettingsButton onClick={() => setShowSettings(true)} settings={settings} />
            </div>
            <EmptyState onCreateChat={createChat} />
          </>
        ) : (
          <>
            <div className="chat-area-header">
              <SettingsButton onClick={() => setShowSettings(true)} settings={settings} />
            </div>
            <Messages
              messages={messages}
              streaming={streaming}
              usageData={usageData}
              question={question}
              questionAnswer={questionAnswer}
              setQuestionAnswer={setQuestionAnswer}
              showQuestion={showQuestion}
              setShowQuestion={setShowQuestion}
              answerQuestion={answerQuestion}
              input={input}
              setInput={setInput}
              handleKeyDown={handleKeyDown}
              sendMessage={sendMessage}
              sendStreamMessage={sendStreamMessage}
            />
          </>
        )}
      </main>
      <SettingsModal
        show={showSettings}
        onClose={() => setShowSettings(false)}
        settings={settings}
        onSwitch={switchModel}
      />
    </div>
  )
}

function SettingsButton({ onClick, settings }) {
  return (
    <button className="settings-top-btn" onClick={onClick}>
      ⚙ {settings?.provider}/{settings?.model}
    </button>
  )
}