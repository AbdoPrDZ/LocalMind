import { UserCard, AssistantMessage } from './MessageBubble'
import QuestionBar from './QuestionBar'
import InputBar from './InputBar'
import UsageBar from './UsageBar'

export default function Messages({ messages, streaming, activeChat, usageData, question, questionAnswer, setQuestionAnswer, showQuestion, setShowQuestion, answerQuestion, input, setInput, handleKeyDown, sendMessage, sendStreamMessage }) {
  return (
    <>
      <div className="messages">
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <div className="msg-bubble">
              {m.role === 'user' ? (
                <UserCard content={m.content} />
              ) : (
                <AssistantMessage content={m.content} />
              )}
            </div>
          </div>
        ))}
        {streaming && <div className="msg assistant"><div className="msg-bubble typing">Thinking...</div></div>}
      </div>
      <UsageBar usageData={usageData} />
      {showQuestion && question && (
        <QuestionBar
          question={question}
          questionAnswer={questionAnswer}
          setQuestionAnswer={setQuestionAnswer}
          answerQuestion={answerQuestion}
        />
      )}
      <InputBar
        input={input}
        setInput={setInput}
        handleKeyDown={handleKeyDown}
        sendMessage={sendMessage}
        sendStreamMessage={sendStreamMessage}
        streaming={streaming}
      />
    </>
  )
}