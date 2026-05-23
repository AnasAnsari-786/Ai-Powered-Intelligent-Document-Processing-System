from fastapi import APIRouter, HTTPException
from pathlib import Path
from app.models.chat import ChatRequest
from app.services.rag_pipeline import answer_question

router = APIRouter(prefix="/chat", tags=["Chat"])

UPLOAD_DIR = Path("data/uploads")

@router.post("/ask")
def ask_question(payload: ChatRequest) -> dict:
    try:
        # Check if any PDF exists
        pdf_files = list(UPLOAD_DIR.glob("*.pdf"))
        
        if not pdf_files:
            return {
                "answer": "📄 No documents found. Please upload a PDF file first using the upload button on the left.",
                "citations": [],
                "status": "no_documents"
            }
        
        # If documents exist, process normally
        history = [{"question": item.question, "answer": item.answer} for item in payload.chat_history]
        result = answer_question(payload.question, chat_history=history)
        
        # Ensure result has the expected format
        if isinstance(result, dict):
            return result
        else:
            return {
                "answer": str(result),
                "citations": []
            }
            
    except Exception as e:
        return {
            "answer": f"Something went wrong: {str(e)}",
            "citations": []
        }