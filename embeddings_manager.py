from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from typing import List
import chromadb
from config import Config

class EmbeddingsManager:
    """Manage embeddings and vector store"""
    
    def __init__(self):
        """Initialize embeddings and vector store"""
        self.embeddings = OllamaEmbeddings(
            model=Config.EMBEDDING_MODEL,
            base_url="http://localhost:11434"
        )
        self.vector_store = None
    
    def create_embeddings(self, documents: List):
        """
        Create embeddings for documents and store in vector database
        
        Args:
            documents: List of Document objects
            
        Returns:
            Chroma vector store
        """
        print("Creating embeddings...")
        
        # Create vector store
        self.vector_store = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            persist_directory=Config.VECTOR_STORE_PATH,
            collection_metadata={"hnsw:space": "cosine"}
        )
        
        # Persist the database
        self.vector_store.persist()
        print(f"Embeddings created and stored in {Config.VECTOR_STORE_PATH}")
        
        return self.vector_store
    
    def load_vector_store(self):
        """Load existing vector store"""
        self.vector_store = Chroma(
            persist_directory=Config.VECTOR_STORE_PATH,
            embedding_function=self.embeddings
        )
        return self.vector_store
    
    def get_retriever(self, search_type: str = "similarity", k: int = 4):
        """
        Get a retriever from the vector store
        
        Args:
            search_type: Type of search ("similarity", "mmr", "similarity_score_threshold")
            k: Number of documents to retrieve
            
        Returns:
            Retriever object
        """
        if self.vector_store is None:
            self.load_vector_store()
        
        # Configure search kwargs based on search type
        search_kwargs = {"k": k}
        
        if search_type == "mmr":
            search_kwargs.update({
                "fetch_k": min(20, k * 3),
                "lambda_mult": 0.5
            })
        
        retriever = self.vector_store.as_retriever(
            search_type=search_type,
            search_kwargs=search_kwargs
        )
        
        return retriever