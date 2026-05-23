from langchain_ollama import ChatOllama
from app.core.config import settings


def get_llm():
    return ChatOllama(
        model=settings.model_name,
        temperature=0,
        num_ctx=1024
    )
