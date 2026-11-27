export default function EmptyState({ onCreateChat }) {
  return (
    <div className="empty-state">
      <h2>Welcome to LocalMind</h2>
      <p>Select a chat or create a new one to start talking.</p>
      <button onClick={onCreateChat} className="btn-primary">Start Chatting</button>
    </div>
  )
}