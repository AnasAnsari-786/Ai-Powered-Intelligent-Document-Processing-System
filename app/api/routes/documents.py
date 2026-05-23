from pathlib import Path
import shutil

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.document_loader import load_pdf
from app.services.text_splitter import split_pages_into_documents
from app.services.vector_store import get_vector_store, reset_vector_store

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def rebuild_vector_store() -> None:
    vectordb = reset_vector_store()

    for pdf_path in UPLOAD_DIR.glob("*.pdf"):
        result = load_pdf(pdf_path)
        docs = split_pages_into_documents(result["pages_data"], source=pdf_path.name)
        if docs:
            vectordb.add_documents(docs)


@router.get("")
def list_documents() -> dict:
    files = []
    for p in UPLOAD_DIR.glob("*.pdf"):
        files.append({"filename": p.name})
    return {"documents": files}


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> dict:
    try:
        filename = Path(file.filename).name
        file_path = UPLOAD_DIR / filename

        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = load_pdf(file_path)
        pages_data = result["pages_data"]

        docs = split_pages_into_documents(pages_data, source=filename)

        if not docs:
            raise ValueError("No text chunks were created from the PDF.")

        vectordb = get_vector_store()
        vectordb.add_documents(docs)

        return {
            "filename": filename,
            "pages": result["pages"],
            "chunks_created": len(docs),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{filename}")
def delete_document(filename: str) -> dict:
    safe_filename = Path(filename).name
    file_path = UPLOAD_DIR / safe_filename

    if safe_filename != filename or file_path.suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="Invalid PDF filename.")

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Document not found.")

    try:
        file_path.unlink()
        rebuild_vector_store()
        return {"filename": safe_filename, "deleted": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
