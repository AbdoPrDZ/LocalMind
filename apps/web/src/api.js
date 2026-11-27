const API = '/api'

export async function fetchChats(chatId) {
  const url = chatId ? `${API}/chats/${chatId}/history` : `${API}/chats`
  try {
    const res = await fetch(url)
    if (!res.ok) return null
    return await res.json()
  } catch (e) { console.error(e); return null }
}

export async function fetchSettings(setSettings) {
  try {
    const res = await fetch(`${API}/settings`)
    if (!res.ok) return null
    const data = await res.json()
    if (setSettings) setSettings(data)
    return data
  } catch (e) { console.error(e); return null }
}

export async function fetchUsage(chatId) {
  try {
    const res = await fetch(`${API}/chats/${chatId}/usage`)
    if (!res.ok) return null
    return await res.json()
  } catch (e) { console.error(e); return null }
}

export async function createChat() {
  try {
    const res = await fetch(`${API}/chats`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({}),
    })
    if (!res.ok) return null
    return await res.json()
  } catch (e) { console.error(e); return null }
}

export async function switchModel(provider, model) {
  try {
    const res = await fetch(`${API}/settings/model`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ provider, model }),
    })
    if (!res.ok) {
      const data = await res.json()
      throw new Error(data.detail || 'Unknown error')
    }
    return await res.json()
  } catch (e) { throw e }
}

export async function fetchQuestions(chatId, setQuestion, setShowQuestion) {
  try {
    const res = await fetch(`${API}/chats/${chatId}/questions`)
    if (!res.ok) return
    const data = await res.json()
    if (data.length > 0 && data[0].state === 'pending') {
      setQuestion(data[0])
      setShowQuestion(true)
    }
  } catch (e) { console.error(e) }
}

export async function answerQuestion(chatId, questionId, answer) {
  try {
    const res = await fetch(
      `${API}/chats/${chatId}/questions/${questionId}/answer`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ answer }),
      }
    )
    return res.ok
  } catch (e) { console.error(e); return false }
}

export async function sendMessageAPI(chatId, message) {
  try {
    const res = await fetch(`${API}/chats/${chatId}/messages`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
    })
    return await res.json()
  } catch (e) { console.error(e); throw e }
}

export async function sendStreamMessageAPI(chatId, message) {
  try {
    const res = await fetch(`${API}/chats/${chatId}/messages/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'text/event-stream' },
      body: JSON.stringify({ message }),
    })
    return res
  } catch (e) { console.error(e); throw e }
}

export async function fetchPages() {
  try {
    const res = await fetch(`${API}/pages`)
    if (!res.ok) return null
    const data = await res.json()
    return data.pages || []
  } catch (e) { console.error(e); return null }
}

export async function getPage(name) {
  try {
    const res = await fetch(`${API}/pages/${name}`)
    if (!res.ok) return null
    return await res.json()
  } catch (e) { console.error(e); return null }
}

export async function createPage(name, content) {
  try {
    const res = await fetch(`${API}/pages`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, content }),
    })
    if (!res.ok) return null
    return await res.json()
  } catch (e) { console.error(e); return null }
}