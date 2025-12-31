import os
from pathlib import Path

class Config:
    CODE_DIR = "todo_project"
    
    VECTOR_STORE_PATH = "vector_store/chroma_db"
    
    EMBEDDING_MODEL = "nomic-embed-text"
    OLLAMA_LLM = "deepseek-coder:latest"
    
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    SUPPORTED_EXTENSIONS = {'.py', '.txt', '.md', '.json', '.yaml', '.yml'}

    GROQ_API_KEY = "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"
    
    @staticmethod
    def ensure_directories():
        """Ensure all necessary directories exist"""
        Path(Config.VECTOR_STORE_PATH).parent.mkdir(parents=True, exist_ok=True)