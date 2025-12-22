import os
from pathlib import Path
from code_loader import CodeLoader
from code_splitter import CodeSplitter
from embeddings_manager import EmbeddingsManager
from config import Config
import json
from datetime import datetime

class IngestionPipeline:
    """Main pipeline for ingesting code files"""
    
    def __init__(self):
        self.loader = CodeLoader()
        self.splitter = CodeSplitter()
        self.embeddings_manager = EmbeddingsManager()
    
    def run(self, directory: str = None, force_recreate: bool = False):
        """
        Run the complete ingestion pipeline
        
        Args:
            directory: Directory containing code files
            force_recreate: Force recreation of vector store
        """
        print("=" * 50)
        print("Starting Code Ingestion Pipeline")
        print("=" * 50)
        
        # Check if vector store already exists
        if not force_recreate and Path(Config.VECTOR_STORE_PATH).exists():
            print("Vector store already exists. Use force_recreate=True to recreate.")
            return
        
        # Ensure directories exist
        Config.ensure_directories()
        
        # Step 1: Load code files
        print("\n1. Loading code files...")
        documents = self.loader.load_code_files(directory)
        
        if not documents:
            print("No documents loaded. Exiting.")
            return
        
        # Display statistics
        stats = self.loader.get_file_stats(documents)
        print(f"\nLoaded {stats['total_files']} files")
        print(f"File types: {stats['file_types']}")
        
        # Step 2: Split documents into chunks
        print("\n2. Splitting documents into chunks...")
        chunks = self.splitter.split_documents(documents)
        print(f"Created {len(chunks)} chunks")
        
        # Step 3: Create embeddings and store in vector database
        print("\n3. Creating embeddings and storing in vector database...")
        vector_store = self.embeddings_manager.create_embeddings(chunks)
        
        # Save metadata about the ingestion
        self._save_ingestion_metadata(stats, len(chunks))
        
        print("\n" + "=" * 50)
        print("Ingestion Pipeline Completed Successfully!")
        print("=" * 50)
    
    def _save_ingestion_metadata(self, stats: dict, total_chunks: int):
        """Save metadata about the ingestion process"""
        metadata = {
            'ingestion_stats': {
                'total_files': stats['total_files'],
                'file_types': stats['file_types'],
                'total_chunks': total_chunks,
                'chunk_size': Config.CHUNK_SIZE,
                'chunk_overlap': Config.CHUNK_OVERLAP,
                'embedding_model': Config.EMBEDDING_MODEL
            },
            'timestamp': str(datetime.now())
        }
        
        metadata_path = Path(Config.VECTOR_STORE_PATH) / "ingestion_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Ingestion metadata saved to: {metadata_path}")

if __name__ == "__main__":
    # Example usage
    pipeline = IngestionPipeline()
    pipeline.run(force_recreate=True)