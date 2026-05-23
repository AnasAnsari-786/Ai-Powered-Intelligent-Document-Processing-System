from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.health import router as health_router
from app.api.routes.documents import router as documents_router
from app.api.routes.chat import router as chat_router

app = FastAPI(
    title="AI Document Assistant API",
    version="0.1.0",
    description="Backend API for document upload and AI-powered question answering.",
)

app.include_router(health_router)
app.include_router(documents_router)
app.include_router(chat_router)

frontend_dir = Path("frontend")
app.mount("/frontend", StaticFiles(directory=frontend_dir), name="frontend")


@app.get("/")
def root():
    return FileResponse(frontend_dir / "index.html")