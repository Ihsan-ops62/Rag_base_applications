

from typing import Dict, Any, List

from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from embeddings_manager import EmbeddingsManager
from config import Config



class RetrievalPipeline:
    """
    Modern RAG pipeline using LCEL (NO RetrievalQA)
    """

    def __init__(self, model_name: str = "codellama" ):
        self.embeddings_manager = EmbeddingsManager()

        self.llm = Ollama(
            model=model_name,
            base_url="http://localhost:11434",
            temperature=0.1,
            num_predict=2048,
        )

        self.retriever = None
        self.rag_chain = None

        self.embeddings_manager.load_vector_store()

    def setup_retriever(self, search_type: str = "similarity", k: int = 4):
        self.retriever = self.embeddings_manager.get_retriever(
            search_type=search_type,
            k=k
        )

    def create_prompt_template(self) -> PromptTemplate:
        return PromptTemplate(
            input_variables=["context", "question"],
            template="""
You are an expert Django code generator.

STRICT RULES:
- Output ONLY Python/Django code
- Add comments ONLY above classes and functions
- No explanations, no markdown, no extra text
- use my code store in the vector database and ONLY that code to answer
- avoid making up functions or classes that do not exist in my codebase
- avoid using external libraries that are not in my codebase
- avoid extra notes or commentary CONTEXT:
{context}

Context (from existing codebase):
{context}

Question:
{question}

Answer:
"""
        )

    def setup_rag_chain(self):
        if self.retriever is None:
            self.setup_retriever()

        prompt = self.create_prompt_template()

        self.rag_chain = (
            {
                "context": self.retriever,
                "question": RunnablePassthrough()
            }
            | prompt
            | self.llm
            | StrOutputParser()
        )

    def query(self, question: str) -> Dict[str, Any]:
        if self.rag_chain is None:
            self.setup_rag_chain()

        try:
            answer = self.rag_chain.invoke(question)

            return {
                "answer": answer,
                'sources': [],
                "metadata": {
                    "question": question,
                    "model": self.llm.model,
                }
            }

        except Exception as e:
            return {
                "answer": f"Error processing query: {str(e)}",
                "metadata": {"error": str(e)},
                'sources': [],
                
            }

    def search_similar_code(self, code_snippet: str, k: int = 3) -> List[Dict[str, Any]]:
        if self.embeddings_manager.vector_store is None:
            self.embeddings_manager.load_vector_store()

        results = self.embeddings_manager.vector_store.similarity_search_with_relevance_scores(
            code_snippet,
            k=k
        )

        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                "file": doc.metadata.get("file_path", "Unknown"),
                "content": doc.page_content,
                "similarity_score": score,
                "metadata": doc.metadata,
            })

        return formatted_results
