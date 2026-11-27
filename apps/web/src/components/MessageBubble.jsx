import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import Card from './ui/Card'

export function UserCard({ content }) {
  return (
    <Card className="msg-card" header="You">
      <div className="msg-card-body">{content}</div>
    </Card>
  )
}

export function AssistantMessage({ content }) {
  return (
    <div className="msg assistant">
      <div className="msg-bubble">
        <ReactMarkdown remarkPlugins={[remarkGfm]} className="msg-bullet">
          {content}
        </ReactMarkdown>
      </div>
    </div>
  )
}