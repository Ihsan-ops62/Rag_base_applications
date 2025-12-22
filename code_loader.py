import os
from pathlib import Path
from typing import List, Dict, Any
from langchain_community.document_loaders import TextLoader, PythonLoader
from langchain_core.documents  import Document
from config import Config

class CodeLoader:
    """Load Python code files from directory"""
    
    @staticmethod
    def load_code_files(directory: str = None) -> List[Document]:
        """
        Load all Python code files from the specified directory
        
        Args:
            directory: Directory containing Python files
            
        Returns:
            List of Document objects
        """
        if directory is None:
            directory = Config.CODE_DIR
        
        documents = []
        code_dir = Path(directory)
        
        if not code_dir.exists():
            raise ValueError(f"Directory {directory} does not exist")
        for file_path in code_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix in Config.SUPPORTED_EXTENSIONS:
                try:
                    if file_path.suffix == '.py':
                        loader = PythonLoader(str(file_path))
                    else:
                        loader = TextLoader(str(file_path))
                    
                    loaded_docs = loader.load()
                    
                    for doc in loaded_docs:
                        doc.metadata.update({
                            'source': str(file_path),
                            'file_name': file_path.name,
                            'file_path': str(file_path.relative_to(code_dir)),
                            'file_type': file_path.suffix,
                            'file_size': file_path.stat().st_size
                        })
                    
                    documents.extend(loaded_docs)
                    print(f"✓ Loaded: {file_path.relative_to(code_dir)}")
                    
                except Exception as e:
                    print(f"✗ Error loading {file_path}: {e}")
        
        print(f"\nTotal files loaded: {len(documents)}")
        return documents
    
    @staticmethod
    def get_file_stats(documents: List[Document]) -> Dict[str, Any]:
        stats = {
            'total_files': len(documents),
            'file_types': {},
            'total_characters': 0,
            'sources': set()
        }
        
        for doc in documents:
            file_type = doc.metadata.get('file_type', 'unknown')
            stats['file_types'][file_type] = stats['file_types'].get(file_type, 0) + 1
            stats['total_characters'] += len(doc.page_content)
            stats['sources'].add(doc.metadata.get('source', 'unknown'))
        
        stats['unique_sources'] = len(stats['sources'])
        return stats