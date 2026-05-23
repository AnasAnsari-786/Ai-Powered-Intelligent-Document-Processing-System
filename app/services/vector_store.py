from app.services.embeddings import get_embeddings
from langchain_core.vectorstores import InMemoryVectorStore


_vector_store = None


def get_vector_store():
    global _vector_store
    if _vector_store is None:
        _vector_store = InMemoryVectorStore(get_embeddings())
    return _vector_store


def reset_vector_store():
    global _vector_store
    _vector_store = InMemoryVectorStore(get_embeddings())
    return _vector_store
