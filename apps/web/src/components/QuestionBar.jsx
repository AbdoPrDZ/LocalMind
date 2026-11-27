import Button from './ui/Button'
import Input from './ui/Input'

export default function QuestionBar({ question, questionAnswer, setQuestionAnswer, answerQuestion }) {
  return (
    <div className="question-bar">
      <p><strong>{question.question}</strong></p>
      {question.options && (
        <div className="question-options">
          {question.options.map((opt, i) => (
            <button key={i} onClick={() => setQuestionAnswer(opt)}
              className={questionAnswer === opt ? 'selected' : ''}>
              {opt}
            </button>
          ))}
        </div>
      )}
      <div className="question-input-row">
        <Input value={questionAnswer} onChange={e => setQuestionAnswer(e.target.value)}
          placeholder={question.allow_free_text ? 'Type your answer...' : 'Select or type...'} />
        <Button onClick={answerQuestion} disabled={!questionAnswer.trim()}>Answer</Button>
      </div>
    </div>
  )
}