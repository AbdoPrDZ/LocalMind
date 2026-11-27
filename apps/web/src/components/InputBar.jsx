import Button from './ui/Button'
import Input from './ui/Input'

export default function InputBar({ input, setInput, handleKeyDown, sendMessage, sendStreamMessage, streaming }) {
  return (
    <div className="input-bar">
      <Input value={input} onChange={e => setInput(e.target.value)}
        onKeyDown={handleKeyDown} placeholder={streaming ? 'Streaming...' : 'Type a message...'}
        disabled={streaming} />
      <Button onClick={streaming ? sendStreamMessage : sendMessage}
        disabled={streaming || !input.trim()}>
        {streaming ? 'Streaming' : 'Send'}
      </Button>
    </div>
  )
}