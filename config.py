import os
from pathlib import Path

class Config:
    CODE_DIR = "todo_project"
    
    VECTOR_STORE_PATH = "vector_store/chroma_db"
    
    EMBEDDING_MODEL = "nomic-embed-text"
    # OLLAMA_LLM = "deepseek-coder:latest"
    
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    SUPPORTED_EXTENSIONS = {'.py', '.txt', '.md', '.json', '.yaml', '.yml'}
    
    @staticmethod
    def ensure_directories():
        """Ensure all necessary directories exist"""
        Path(Config.VECTOR_STORE_PATH).parent.mkdir(parents=True, exist_ok=True)