from pathlib import Path
from pypdf import PdfReader


def load_pdf(file_path: Path) -> dict:
    reader = PdfReader(str(file_path))

    pages_data = []
    full_text_parts = []

    for i, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        full_text_parts.append(page_text)
        pages_data.append(
            {
                "page": i,
                "text": page_text,
            }
        )

    full_text = "\n".join(full_text_parts)

    return {
        "pages": len(reader.pages),
        "text": full_text,
        "characters": len(full_text),
        "pages_data": pages_data,
    }