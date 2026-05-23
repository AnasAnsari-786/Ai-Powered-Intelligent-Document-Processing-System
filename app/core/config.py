from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # model_name: str = "llama3"
    embedding_model: str = "nomic-embed-text"
    model_name: str = "llama3.2:3b"
    # embedding_model: str = "mxbai-embed-large"
    
    upload_dir: str = "data/uploads"
    vector_db_dir: str = "data/vectordb"

    class Config:
        env_file = ".env"

settings = Settings()