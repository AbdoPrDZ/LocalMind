import Button from './ui/Button'

export default function Sidebar({ chats, activeChat, onOpenChat, onCreateChat, activeView, setActiveView, pages, onSelectPage }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h1>LocalMind</h1>
        <Button onClick={onCreateChat} disabled={false} className="btn-new">+ New Chat</Button>
      </div>
      <div className="sidebar-tabs">
        <button
          className={activeView === 'chat' ? 'active' : ''}
          onClick={() => setActiveView('chat')}
        >Chats</button>
        <button
          className={activeView === 'page' ? 'active' : ''}
          onClick={() => setActiveView('page')}
        >Pages</button>
      </div>
      {activeView === 'chat' ? (
        <ul className="chat-list">
          {chats.map(c => (
            <li key={c.id}
              className={activeChat?.id === c.id ? 'active' : ''}
              onClick={() => onOpenChat(c)}>
              <span className="chat-title">{c.title || '(untitled)'}</span>
              <span className="chat-msgs">{c.messages} msg{c.messages !== 1 ? 's' : ''}</span>
            </li>
          ))}
        </ul>
      ) : (
        <ul className="pages-list-sidebar">
          {pages.map(p => (
            <li key={p.name} onClick={() => onSelectPage(p.name)}>
              {p.name}
            </li>
          ))}
        </ul>
      )}
    </aside>
  )
}