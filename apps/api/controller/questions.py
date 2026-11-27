"""Pending-question endpoints: list questions the model is waiting on and answer them."""

from fastapi import APIRouter, HTTPException

from apps.api.schemas import QuestionAnswerRequest, QuestionItem
from apps.api.store import QUESTIONS, get_chat_record_or_404

router = APIRouter(tags=["questions"])


@router.get("/chats/{chat_id}/questions", response_model=list[QuestionItem])
def list_questions(chat_id: int) -> list[dict]:
  get_chat_record_or_404(chat_id)
  return QUESTIONS.list_for_chat(chat_id)


@router.post("/chats/{chat_id}/questions/{question_id}/answer")
def answer_question(
  chat_id: int,
  question_id: str,
  req: QuestionAnswerRequest,
) -> dict:
  item = QUESTIONS.get(question_id)
  if item is None or item.chat_id != chat_id:
    raise HTTPException(status_code=404, detail="Question not found for this chat.")
  if item.state != "pending":
    raise HTTPException(status_code=409, detail=f"Question is already {item.state}.")
  if not QUESTIONS.respond(question_id, req.answer):
    raise HTTPException(status_code=409, detail="Question is no longer pending.")
  return {"id": question_id, "chat_id": chat_id, "state": "answered"}