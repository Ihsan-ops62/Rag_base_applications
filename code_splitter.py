# from langchain_text_splitters import (
#     RecursiveCharacterTextSplitter,
#     Language,
#     PythonCodeTextSplitter
# )
# from langchain_core.documents  import Document
# from typing import List
# from config import Config

# class CodeSplitter:
#     @staticmethod
#     def split_documents(documents: List[Document]) -> List[Document]:
#         """
#         Split code documents into chunks
        
#         Args:
#             documents: List of Document objects
            
#         Returns:
#             List of split Document objects
#         """
#         # Create different splitters for different file types
#         python_splitter = PythonCodeTextSplitter(
#             chunk_size=Config.CHUNK_SIZE,
#             chunk_overlap=Config.CHUNK_OVERLAP
#         )
        
#         general_splitter = RecursiveCharacterTextSplitter(
#             chunk_size=Config.CHUNK_SIZE,
#             chunk_overlap=Config.CHUNK_OVERLAP,
#             separators=["\n\n", "\n", " ", ""]
#         )
        
#         all_chunks = []
        
#         for doc in documents:
#             file_type = doc.metadata.get('file_type', '')
            
#             try:
#                 if file_type == '.py':
#                     # Use Python-specific splitter
#                     chunks = python_splitter.split_documents([doc])
#                 else:
#                     # Use general text splitter for other files
#                     chunks = general_splitter.split_documents([doc])
                
#                 # Preserve metadata in each chunk
#                 for chunk in chunks:
#                     chunk.metadata.update(doc.metadata)
#                     chunk.metadata['chunk_index'] = len(all_chunks)
                
#                 all_chunks.extend(chunks)
                
#             except Exception as e:
#                 print(f"Error splitting document {doc.metadata.get('source')}: {e}")
#                 # Fallback to general splitter
#                 try:
#                     chunks = general_splitter.split_documents([doc])
#                     for chunk in chunks:
#                         chunk.metadata.update(doc.metadata)
#                         chunk.metadata['chunk_index'] = len(all_chunks)
#                     all_chunks.extend(chunks)
#                 except:
#                     print(f"Failed to split: {doc.metadata.get('source')}")
        
#         print(f"Total chunks created: {len(all_chunks)}")
#         return all_chunks


import ast
from langchain_core.documents import Document
from typing import List
from config import Config

class CodeSplitter:
    @staticmethod
    def split_documents(documents: List[Document]) -> List[Document]:
        all_chunks = []

        for doc in documents:
            code = doc.page_content
            try:
                tree = ast.parse(code)
                for node in tree.body:
                    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                        start = node.lineno - 1  # AST lineno is 1-indexed
                        end = getattr(node, 'end_lineno', start)  # Python 3.8+
                        lines = code.splitlines()[start:end]
                        chunk_text = "\n".join(lines)

                        chunk_doc = Document(
                            page_content=chunk_text,
                            metadata={**doc.metadata, "chunk_index": len(all_chunks)}
                        )
                        all_chunks.append(chunk_doc)
                # If no functions/classes, fallback to whole file
                if not all_chunks:
                    all_chunks.append(Document(
                        page_content=code,
                        metadata={**doc.metadata, "chunk_index": len(all_chunks)}
                    ))
            except Exception as e:
                print(f"Error splitting {doc.metadata.get('source')}: {e}")
                # Fallback to whole file
                all_chunks.append(Document(
                    page_content=code,
                    metadata={**doc.metadata, "chunk_index": len(all_chunks)}
                ))

        print(f"Total chunks created: {len(all_chunks)}")
        return all_chunks
