export default function ChatList({ chats, activeChat, onOpenChat }) {
  return (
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
  )
}