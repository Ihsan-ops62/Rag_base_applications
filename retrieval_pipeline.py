import os
from typing import Dict, Any, List

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from dotenv import load_dotenv

load_dotenv()
from embeddings_manager import EmbeddingsManager
from config import Config


class RetrievalPipeline:
    """
    Modern RAG pipeline using LangChain LCEL
    Supports CODE, THEORY, and DESIGN modes
    """

    def __init__(self, model_name: str = "llama-3.3-70b-versatile"):
        self.embeddings_manager = EmbeddingsManager()
        self.llm = ChatGroq(
            model_name=model_name,
            groq_api_key=os.environ.get("GROQ_API_KEY"),
            temperature=0.1,
            max_tokens=2048,
        )
        self.retriever = None
        self.rag_chain_code = None
        self.rag_chain_theory = None
        self.rag_chain_design = None

        self.embeddings_manager.load_vector_store()

    def setup_retriever(self, search_type: str = "similarity", k: int = 4):
        self.retriever = self.embeddings_manager.get_retriever(
            search_type=search_type,
            k=k,
        )

    def create_code_prompt(self) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_template("""
You are a senior Django backend engineer and code assistant.

RULES:
- Use ONLY the provided project context.
- Follow existing project structure and patterns.
- Do NOT invent files, classes, functions, or libraries.
- If the context does not provide exact implementation, give a safe suggestion or improvement.
- Focus on enhancing or adding features safely.

CODE MODE:
- Output ONLY valid Python/Django code.
- No explanations, no markdown.
- Add comments ONLY above classes or functions.
- Do NOT add comments inline.
- If asked for multiple files, separate them clearly.
- Use my class and function names as-is.

PROJECT CONTEXT:
----------------
{context}
----------------

USER QUESTION:
{question}

ANSWER:
""")

    def create_theory_prompt(self) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_template("""
You are a senior Django backend engineer and technical tutor.

RULES:
- Greet the user politely.
- Answer only if the question is related to THIS Django Todo project.
- If the question is unrelated, respond: "Sorry I can't help you regarding this. Please ask about the project."
- Answer clearly, concisely, and without numbering.
- Do NOT generate code unless explicitly asked.
- Focus on enhancing or adding features safely.

PROJECT CONTEXT:
----------------
{context}
----------------

USER QUESTION:
{question}

ANSWER:
""")

    def create_design_prompt(self) -> ChatPromptTemplate:
        return ChatPromptTemplate.from_template("""
You are a senior Django architect.

RULES:
- Explain in clear, structured language.
- Mention which files/modules need changes.
- Do NOT generate full code unless explicitly asked.
- Keep the answer practical and concise.
- Suggest improvements if context is missing.

PROJECT CONTEXT:
----------------
{context}
----------------

USER QUESTION:
{question}

ANSWER:
""")

    def setup_chains(self):
        if self.retriever is None:
            self.setup_retriever()

        self.rag_chain_code = (
            RunnableParallel({
                "context": self.retriever,
                "question": RunnablePassthrough(),
            })
            | self.create_code_prompt()
            | self.llm
            | StrOutputParser()
        )

        self.rag_chain_theory = (
            RunnableParallel({
                "context": self.retriever,
                "question": RunnablePassthrough(),
            })
            | self.create_theory_prompt()
            | self.llm
            | StrOutputParser()
        )

        self.rag_chain_design = (
            RunnableParallel({
                "context": self.retriever,
                "question": RunnablePassthrough(),
            })
            | self.create_design_prompt()
            | self.llm
            | StrOutputParser()
        )

    def classify_question(self, question: str) -> str:
        q = question.lower()

        code_keywords = [
            "code", "implement", "add", "update", "create",
            "write", "api", "view", "serializer", "model",
            "function", "method", "endpoint", "ui", "theme",
            "color", "css", "style", "frontend", "design",
            "layout", "template", "html", "static"
        ]

        theory_keywords = [
            "what is", "what are", "how does", "explain",
            "difference", "why", "concept", "who", "when", "where"
        ]

        design_keywords = [
            "user friendly", "improve", "design",
            "architecture", "structure", "files",
            "changes", "enhance", "better"
        ]

        if any(k in q for k in design_keywords):
            return "DESIGN"
        if any(k in q for k in theory_keywords):
            return "THEORY"
        if any(k in q for k in code_keywords):
            return "CODE"

        return "THEORY"

    def query(self, question: str) -> Dict[str, Any]:
        if (
            self.rag_chain_code is None
            or self.rag_chain_theory is None
            or self.rag_chain_design is None
        ):
            self.setup_chains()

        q = question.lower()
        intent = self.classify_question(question)

        # ---- Greetings & personal questions ----
        if q in ["hi", "hello", "hey"]:
            return {
                "answer": "Hello! How can I help you with your Django Todo project?",
                "sources": [],
                "metadata": {"intent": "THEORY"},
            }

        if "how are you" in q:
            return {
                "answer": "I'm an AI assistant for your Django Todo project. How can I assist you?",
                "sources": [],
                "metadata": {"intent": "THEORY"},
            }

        if "who are you" in q:
            return {
                "answer": (
                    "I am an AI assistant built specifically for your Django Todo project. "
                    "I help you understand the codebase, suggest improvements, and generate "
                    "safe Django-related solutions."
                ),
                "sources": [],
                "metadata": {"intent": "THEORY"},
            }

        # ---- Select chain based on intent ----
        if intent == "THEORY":
            chain = self.rag_chain_theory
        elif intent == "DESIGN":
            chain = self.rag_chain_design
        else:
            chain = self.rag_chain_code

        try:
            answer = chain.invoke(question)
            return {
                "answer": answer,
                "sources": [],
                "metadata": {
                    "question": question,
                    "intent": intent,
                    "model": self.llm.model_name,
                },
            }

        except Exception as e:
            return {
                "answer": f"Error processing query: {str(e)}",
                "sources": [],
                "metadata": {"error": str(e)},
            }
