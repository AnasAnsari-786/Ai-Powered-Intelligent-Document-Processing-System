from app.services.llm_service import get_llm
from app.services.retriever import retrieve_chunks


def answer_question(question: str, chat_history: list | None = None) -> dict:
    docs = retrieve_chunks(question)

    if not docs:
        return {
            "answer": "I could not find relevant information in the uploaded documents.",
            "citations": [],
        }

    context = "\n\n".join(
        f"[Source: {doc.metadata.get('source', 'unknown')}, Page: {doc.metadata.get('page', 'unknown')}]\n{doc.page_content}"
        for doc in docs
    )

    history_text = ""
    if chat_history:
        history_lines = []
        for item in chat_history[-5:]:
            history_lines.append(f"User: {item['question']}")
            history_lines.append(f"Assistant: {item['answer']}")
        history_text = "\n".join(history_lines)

    prompt = f"""
You are a helpful AI assistant answering questions only from the provided document context.

Conversation history:
{history_text}

Question:
{question}

Context:
{context}

Instructions:
- Answer only from the context.
- If the answer is not in the context, say you could not find it.
- Be concise and accurate.
- If possible, mention the page number naturally in the answer.
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    seen = set()
    citations = []

    for doc in docs:
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "unknown")
        key = (source, page)

        if key not in seen:
            seen.add(key)
            citations.append(
                {
                    "source": source,
                    "page": page,
                }
            )

    return {
        "answer": response.content,
        "citations": citations,
    }