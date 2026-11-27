import Messages from './Messages'
import EmptyState from './EmptyState'

export default function ChatArea({ activeChat, messages, streaming, usageData, question, questionAnswer, setQuestionAnswer, showQuestion, setShowQuestion, answerQuestion, input, setInput, handleKeyDown, sendMessage, sendStreamMessage, onCreateChat }) {
  return (
    <main className="chat-area">
      {!activeChat ? (
        <EmptyState onCreateChat={onCreateChat} />
      ) : (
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
      )}
    </main>
  )
}