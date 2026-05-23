from app.services.vector_store import get_vector_store


def retrieve_chunks(question: str, k: int = 4):
    vectordb = get_vector_store()
    docs = vectordb.similarity_search(question, k=k)
    return docs