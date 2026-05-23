from pydantic import BaseModel


class ChatTurn(BaseModel):
    question: str
    answer: str


class ChatRequest(BaseModel):
    question: str
    chat_history: list[ChatTurn] = []