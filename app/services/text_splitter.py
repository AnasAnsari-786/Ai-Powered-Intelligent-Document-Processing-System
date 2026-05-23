from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_pages_into_documents(pages_data: list, source: str):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )

    docs = []

    for item in pages_data:
        page_number = item["page"]
        page_text = item["text"]

        if not page_text.strip():
            continue

        chunks = splitter.split_text(page_text)

        for chunk in chunks:
            docs.append(
                Document(
                    page_content=chunk,
                    metadata={
                        "source": source,
                        "page": page_number,
                    },
                )
            )

    return docs