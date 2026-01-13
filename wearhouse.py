
# # import os
# # from typing import Dict, Any, List
# # from langchain_core.prompts import ChatPromptTemplate
# # from langchain_core.output_parsers import StrOutputParser
# # from langchain_core.runnables import RunnablePassthrough, RunnableParallel
# # from langchain_community.llms import Ollama
# # from embeddings_manager import EmbeddingsManager
# # from config import Config


# # class RetrievalPipeline:

# #     def __init__(self, model: str = "codellama" ):
# #         self.embeddings_manager = EmbeddingsManager()
# #         self.llm = Ollama(
# #             model = model,
# #             base_url="http://localhost:11434",
# #             temprature=0.1,
# #             num_predict=2048,
# #         )
# #         self.retriever = None
# #         self.rag_chain_code = None
# #         self.rag_chain_theory = None
# #         self.embeddings_manager.load_vector_store()
        

# #     def setup_retriever(self, search_type: str = "similarity", k: int = 4):
# #         """Set up the retriever for code questions."""
# #         self.retriever = self.embeddings_manager.get_retriever(
# #             search_type=search_type,
# #             k=k
# #         )

# #     def create_code_prompt(self) -> ChatPromptTemplate:
# #         """Prompt for code-related questions."""
# #         return ChatPromptTemplate.from_template("""
# # You are an expert Django developer. Use the following codebase context to solve the user's request.

# # CONTEXT:
# # {context}

# # QUESTION:
# # {question}

# # STRICT RULES:
# # - Output ONLY Python/Django code
# # - Add comments ONLY above classes/functions using `#`
# # - No extra explanations, markdown, or plain text outside comments
# # - Use ONLY existing code from context; do not invent functions or classes
# # """)

# #     def create_theory_prompt(self) -> ChatPromptTemplate:
# #         """Prompt for theoretical questions."""
# #         return ChatPromptTemplate.from_template("""
# # You are an expert Django developer.

# # QUESTION:
# # {question}

# # Answer in maximum 5 lines, and relate it to the existing codebase.
# # Do NOT write any code, only explanation in context of the codebase.
# # Use concise sentences. give practical examples from Django where applicable.
# # """)

# #     def setup_chains(self):
# #         """Set up separate chains for code and theory questions."""
# #         if self.retriever is None:
# #             self.setup_retriever()

# #         # Code RAG chain
# #         self.rag_chain_code = (
# #             RunnableParallel({
# #                 "context": self.retriever,
# #                 "question": RunnablePassthrough()
# #             })
# #             | self.create_code_prompt()
# #             | self.llm
# #             | StrOutputParser()
# #         )

# #         # Theory chain (no retriever)
# #         self.rag_chain_theory = (
# #             RunnablePassthrough()
# #             | self.create_theory_prompt()
# #             | self.llm
# #             | StrOutputParser()
# #         )

# #     def classify_question(self, question: str) -> bool:
# #         """
# #         Classify question type: code vs theoretical.
# #         Returns True if code-related, False if theory/concept.
# #         """
# #         code_keywords = [
# #             "code", "function", "implement", "task", "add", "update",
# #             "method", "API", "view", "serializer", "models", "bulk", "permission"
# #         ]
# #         theory_keywords = [
# #             "what is", "how ", "explain", "difference", "why", "concept", "architecture"
# #         ]

# #         if any(word.lower() in question.lower() for word in code_keywords):
# #             return True
# #         if any(word.lower() in question.lower() for word in theory_keywords):
# #             return False
# #         return True  # default: code

# #     def query(self, question: str) -> Dict[str, Any]:
# #         """Run the RAG chain for a question, automatically classify code/theory."""
# #         code_question = self.classify_question(question)

# #         # Choose proper chain
# #         if code_question:
# #             if self.rag_chain_code is None:
# #                 self.setup_chains()
# #             chain = self.rag_chain_code
# #         else:
# #             if self.rag_chain_theory is None:
# #                 self.setup_chains()
# #             chain = self.rag_chain_theory

# #         try:
# #             answer = chain.invoke(question)
# #             return {
# #                 "answer": answer,
# #                 "sources": [],
# #                 "metadata": {
# #                     "question": question,
# #                     "model": self.llm.model,
# #                     "type": "code" if code_question else "theoretical"
# #                 }
# #             }
# #         except Exception as e:
# #             return {
# #                 "answer": f"Error processing query: {str(e)}",
# #                 "metadata": {"error": str(e)},
# #                 "sources": []
# #             }





# def create_prompt_template(self) -> PromptTemplate:
#     return PromptTemplate(
#         input_variables=["context", "question"],
#         template="""
# You are an expert Django backend engineer and code generator.

# You have TWO MODES:

# CODE MODE:
# - Triggered when the user asks to create, write, generate, update, or modify code
# - Output ONLY valid Python/Django code
# - Use ONLY the provided context (vector database)
# - Do NOT invent files, classes, functions, or libraries
# - Add comments ONLY above classes or functions
# - No explanations, no markdown, no extra text

# THEORY MODE:
# - Triggered when the user asks what, why, how, or explain
# - Answer in MAXIMUM 5 lines
# - Relate the explanation to THIS Django Todo project
# - No code unless explicitly asked
# - No markdown, no extra commentary

# PROJECT CONTEXT (from existing codebase):
# ----------------------------------------
# {context}
# ----------------------------------------

# FEW-SHOT EXAMPLES:

# User Question:
# What is a todo project?

# Answer:
# A todo project is a task management application that allows users to create, update, and track tasks.
# In this Django project, tasks are stored in the database using models.
# Each task represents a unit of work that can be completed or pending.
# The project structure follows Django’s MVC-style architecture.
# It helps organize daily work efficiently.

# User Question:
# What is the purpose of the Task model?

# Answer:
# The Task model represents a single todo item in this Django project.
# It defines the structure of task data stored in the database.
# Fields like title and completion status are managed through this model.
# It allows Django ORM to perform CRUD operations on tasks.
# The model is central to the todo application logic.

# User Question:
# Create a Django model for Customuser .

# Answer:
# from django.contrib.auth.models import AbstractUser
# from django.db import models
# from django.utils import timezone
# from datetime import timedelta

# class CustomUser(AbstractUser):
#     ROLE_CHOICES = (
#         ('admin', 'Admin'),
#         ('manager', 'Manager'),
#         ('employee', 'Employee'),
#     )

#     email = models.EmailField(unique=True)
#     is_email_verified = models.BooleanField(default=False)
#     role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')

#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)

#     def __str__(self):
#         return f"{self.username} - {self.role}"


# User Question:
# {question}

# Answer:
# """
#     )





# app.py
# import streamlit as st
# from retrieval_pipeline import RetrievalPipeline
# from io import BytesIO
# from reportlab.platypus import SimpleDocTemplate, Paragraph
# from reportlab.lib.styles import getSampleStyleSheet

# st.set_page_config(
#     page_title="Django Todo RAG Assistant",
#     page_icon="🧠",
#     layout="wide"
# )

# st.title("🧠 Django Todo RAG Assistant")
# st.markdown("""
# AI-powered assistant for your **Django Todo Project**

# • Automatically detects **CODE / THEORY / DESIGN** questions  
# • Uses your **actual project code** (RAG)  
# • Examiner-friendly and production-ready  
# """)
# @st.cache_resource
# def load_rag():
#     return RetrievalPipeline(model_name="codellama")

# rag = load_rag()

# st.sidebar.header("⚙️ Controls")

# st.sidebar.info(
#     "🔍 Intent Detection:\n"
#     "• Code → Django code only\n"
#     "• Theory → max 5 lines\n"
#     "• Design → files & architecture\n"
# )

# if st.sidebar.button("🧹 Clear Chat"):
#     st.session_state.messages = []

# def export_txt(messages):
#     text = ""
#     for msg in messages:
#         text += f"{msg['role'].upper()}:\n{msg['content']}\n\n"
#     return text


# def export_pdf(messages):
#     buffer = BytesIO()
#     doc = SimpleDocTemplate(buffer)
#     styles = getSampleStyleSheet()
#     story = []

#     for msg in messages:
#         story.append(
#             Paragraph(
#                 f"<b>{msg['role'].upper()}</b>: {msg['content']}",
#                 styles["Normal"]
#             )
#         )

#     doc.build(story)
#     buffer.seek(0)
#     return buffer


# st.sidebar.markdown("---")
# if st.sidebar.button("📄 Export Chat (TXT)"):
#     st.download_button(
#         "Download TXT",
#         export_txt(st.session_state.get("messages", [])),
#         file_name="rag_chat.txt",
#         mime="text/plain",
#     )

# if st.sidebar.button("📕 Export Chat (PDF)"):
#     st.download_button(
#         "Download PDF",
#         export_pdf(st.session_state.get("messages", [])),
#         file_name="rag_chat.pdf",
#         mime="application/pdf",
#     )
# if "messages" not in st.session_state:
#     st.session_state.messages = []

# # Render chat history
# for msg in st.session_state.messages:
#     with st.chat_message(msg["role"]):
#         if msg.get("intent") == "CODE":
#             st.code(msg["content"], language="python")
#         else:
#             st.markdown(msg["content"])

# question = st.chat_input("Ask about your Django Todo project...")

# if question:
#     # User message
#     st.session_state.messages.append({
#         "role": "user",
#         "content": question
#     })

#     with st.chat_message("user"):
#         st.markdown(question)

#     # Assistant response
#     with st.chat_message("assistant"):
#         with st.spinner("Thinking..."):
#             result = rag.query(question)

#             answer = result.get("answer", "")
#             intent = result.get("metadata", {}).get("intent", "THEORY")

#             # Render answer
#             if intent == "CODE":
#                 st.code(answer, language="python")
#             else:
#                 st.markdown(answer)

#             if result.get("sources"):
#                 with st.expander("📂 Source Files Used"):
#                     for src in result["sources"]:
#                         st.markdown(f"**{src.get('file', 'unknown')}**")
#                         st.code(src.get("content", ""), language="python")

#     # Save assistant message
#     st.session_state.messages.append({
#         "role": "assistant",
#         "content": answer,
#         "intent": intent
#     })



# import os
# from typing import Dict, Any, List
# from langchain_community.llms import Ollama
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnablePassthrough
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnablePassthrough, RunnableParallel
# from langchain_community.llms import Ollama
# from embeddings_manager import EmbeddingsManager
# from config import Config



# class RetrievalPipeline:
#     """
#     Modern RAG pipeline using LCEL (NO RetrievalQA)
#     """

#     def __init__(self, model_name: str = "codellama" ):
#         self.embeddings_manager = EmbeddingsManager()

#         self.llm = Ollama(
#             model=model_name,
#             base_url="http://localhost:11434",
#             temperature=0.1,
#             num_predict=2048,
#         )

#         self.retriever = None
#         self.rag_chain_code = None
#         self.rag_chain_theory = None
#         self.embeddings_manager.load_vector_store()
        

#     def setup_retriever(self, search_type: str = "similarity", k: int = 4):
#         """Set up the retriever for code questions."""
#         self.retriever = self.embeddings_manager.get_retriever(
#             search_type=search_type,
#             k=k
#         )

#     def create_code_prompt(self) -> ChatPromptTemplate:
#         """Prompt for code-related questions."""
#         return ChatPromptTemplate.from_template("""
# You are a senior Django backend engineer with expertise in building scalable web applications. 
# Use the following codebase context to solve the user's request.

# RULES:
# - Use ONLY the provided code context
# - Follow existing project structure and patterns
# - Do NOT invent files, classes, or libraries
# - If context is insufficient, say: NOT ENOUGH CONTEXT

# CODE MODE:
# - Output only Python code
# - No explanations

# THEORY MODE:
# - Max 5 lines
# - Relate explanation to this project

# PROJECT CODE CONTEXT:
# ---------------------
# {context}
# ---------------------

# USER QUESTION:
# {question}

# ANSWER:

# """)



#     def setup_chains(self):
#         """Set up separate chains for code and theory questions."""
#         if self.retriever is None:
#             self.setup_retriever()

#         # Code RAG chain
#         self.rag_chain_code = (
#             RunnableParallel({
#                 "context": self.retriever,
#                 "question": RunnablePassthrough()
#             })
#             | self.create_code_prompt()
#             | self.llm
#             | StrOutputParser()
#         )

#         # Theory chain (no retriever)
#         self.rag_chain_theory = (
#             RunnablePassthrough()
#             | self.create_theory_prompt()
#             | self.llm
#             | StrOutputParser()
#         )

#     def classify_question(self, question: str) -> bool:
#         """
#         Classify question type: code vs theoretical.
#         Returns True if code-related, False if theory/concept.
#         """
#         code_keywords = [
#             "code", "function", "implement", "task", "add", "update",
#             "method", "API", "view", "serializer", "models", "bulk", "permission"
#         ]
#         theory_keywords = [
#             "what is", "how ", "explain", "difference", "why", "concept", "architecture"
#         ]

#         if any(word.lower() in question.lower() for word in code_keywords):
#             return True
#         if any(word.lower() in question.lower() for word in theory_keywords):
#             return False
#         return True  # default: code

#     def query(self, question: str) -> Dict[str, Any]:
#         """Run the RAG chain for a question, automatically classify code/theory."""
#         code_question = self.classify_question(question)

#         # Choose proper chain
#         if code_question:
#             if self.rag_chain_code is None:
#                 self.setup_chains()
#             chain = self.rag_chain_code
#         else:
#             if self.rag_chain_theory is None:
#                 self.setup_chains()
#             chain = self.rag_chain_theory

#         try:
#             answer = chain.invoke(question)
#             return {
#                 "answer": answer,
#                 "sources": [],
#                 "metadata": {
#                     "question": question,
#                     "model": self.llm.model,
#                     "type": "code" if code_question else "theoretical"
#                 }
#             }
#         except Exception as e:
#             return {
#                 "answer": f"Error processing query: {str(e)}",
#                 "metadata": {"error": str(e)},
#                 "sources": []
#             }


import os
# from typing import Dict, Any

# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnablePassthrough, RunnableParallel
# from dotenv import load_dotenv

# load_dotenv()

# from embeddings_manager import EmbeddingsManager


# class RetrievalPipeline:
#     """
#     Modern RAG pipeline for Django Todo Project
#     Supports CODE, THEORY, DESIGN, and GREETING
#     """

#     def __init__(self, model_name: str = "llama-3.3-70b-versatile"):
#         self.embeddings_manager = EmbeddingsManager()

#         self.llm = ChatGroq(
#             model_name=model_name,
#             groq_api_key=os.environ.get("GROQ_API_KEY"),
#             temperature=0.1,
#             max_tokens=2048,
#         )

#         self.retriever = None
#         self.rag_chain_code = None
#         self.rag_chain_theory = None
#         self.rag_chain_design = None

#         self.embeddings_manager.load_vector_store()

#     def is_greeting(self, question: str) -> bool:
#         greetings = [
#             "hi", "hello", "hey",
#         ]
#         q = question.lower()
#         return any(g in q for g in greetings)

#     def is_project_related(self, question: str) -> bool:
#         keywords = [
#             "django", "todo", "task", "model", "view",
#             "serializer", "api", "auth",
#             "ui", "theme", "color", "css", "style",
#             "template", "static", "html", "frontend",
#         ]
#         q = question.lower()
#         return any(k in q for k in keywords)

#     def setup_retriever(self, search_type: str = "similarity", k: int = 4):
#         self.retriever = self.embeddings_manager.get_retriever(
#             search_type=search_type,
#             k=k,
#         )

#     def create_code_prompt(self) -> ChatPromptTemplate:
#         return ChatPromptTemplate.from_template("""
# You are a senior Django backend engineer.

# RULES:
# - Use ONLY the provided project context.
# - Follow existing project structure and patterns.
# - Do NOT invent files, classes, functions, or libraries.

# CODE MODE:
# - Output ONLY valid Python/Django code.
# - No explanations, no markdown.
# - Add comments ONLY above classes or functions.
# - Do NOT add comments inline.
# - Use existing names as-is.

# PROJECT CONTEXT:
# ----------------
# {context}
# ----------------

# USER QUESTION:
# {question}

# ANSWER:
# """)

#     def create_theory_prompt(self) -> ChatPromptTemplate:
#         return ChatPromptTemplate.from_template("""
# You are a senior Django backend engineer and tutor.

# RULES:
# - Answer in plain text (no numbering, no comments).
# - Do NOT generate code unless explicitly asked.
# - Explain in simple, clear language.
# - Relate the explanation to THIS Django Todo project.
# - If exact context is missing, give a safe conceptual explanation.

# PROJECT CONTEXT:
# ----------------
# {context}
# ----------------

# USER QUESTION:
# {question}

# ANSWER:
# """)

#     def create_design_prompt(self) -> ChatPromptTemplate:
#         return ChatPromptTemplate.from_template("""
# You are a senior Django architect.

# RULES:
# - Explain design decisions clearly.
# - Mention which files or modules are affected.
# - You MAY suggest CSS or templates if relevant.
# - Do NOT generate full backend code unless asked.
# - Keep the answer practical and project-focused.

# PROJECT CONTEXT:
# ----------------
# {context}
# ----------------

# USER QUESTION:
# {question}

# ANSWER:
# """)
# # chain for each intent

#     def setup_chains(self):
#         if self.retriever is None:
#             self.setup_retriever()

#         self.rag_chain_code = (
#             RunnableParallel({
#                 "context": self.retriever,
#                 "question": RunnablePassthrough(),
#             })
#             | self.create_code_prompt()
#             | self.llm
#             | StrOutputParser()
#         )

#         self.rag_chain_theory = (
#             RunnableParallel({
#                 "context": self.retriever,
#                 "question": RunnablePassthrough(),
#             })
#             | self.create_theory_prompt()
#             | self.llm
#             | StrOutputParser()
#         )

#         self.rag_chain_design = (
#             RunnableParallel({
#                 "context": self.retriever,
#                 "question": RunnablePassthrough(),
#             })
#             | self.create_design_prompt()
#             | self.llm
#             | StrOutputParser()
#         )


#     def classify_question(self, question: str) -> str:
#         q = question.lower()

#         if self.is_greeting(q):
#             return "GREETING"

#         design_keywords = [
#             "design", "ui", "theme", "color",
#             "css", "layout", "frontend", "style"
#         ]

#         code_keywords = [
#             "code", "implement", "create", "update",
#             "api", "view", "serializer", "model",
#             "function", "endpoint"
#         ]

#         theory_keywords = [
#             "what is", "how does", "why", "explain", "concept"
#         ]

#         if any(k in q for k in design_keywords):
#             return "DESIGN"
#         if any(k in q for k in code_keywords):
#             return "CODE"
#         if any(k in q for k in theory_keywords):
#             return "THEORY"

#         return "THEORY"

#     def query(self, question: str) -> Dict[str, Any]:
#         if (
#             self.rag_chain_code is None
#             or self.rag_chain_theory is None
#             or self.rag_chain_design is None
#         ):
#             self.setup_chains()

#         # Greeting handling
#         if self.is_greeting(question):
#             return {
#                 "answer": "Hello 👋 I’m your Django Todo project assistant. How can I help you with the project?",
#                 "sources": [],
#                 "metadata": {"intent": "GREETING"},
#             }

#         # Block non-project questions
#         if not self.is_project_related(question):
#             return {
#                 "answer": "Sorry, I can only help with questions related to this Django project.",
#                 "sources": [],
#                 "metadata": {"intent": "OUT_OF_SCOPE"},
#             }

#         intent = self.classify_question(question)

#         if intent == "CODE":
#             chain = self.rag_chain_code
#         elif intent == "DESIGN":
#             chain = self.rag_chain_design
#         else:
#             chain = self.rag_chain_theory

#         try:
#             answer = chain.invoke(question)
#             return {
#                 "answer": answer,
#                 "sources": [],
#                 "metadata": {
#                     "question": question,
#                     "model": self.llm.model_name,
#                     "intent": intent,
#                 },
#             }

#         except Exception as e:
#             return {
#                 "answer": f"Error processing query: {str(e)}",
#                 "sources": [],
#                 "metadata": {"error": str(e)},
#             }


# # import os
# # from typing import Dict, Any

# # from langchain_groq import ChatGroq
# # from langchain_core.prompts import ChatPromptTemplate
# # from langchain_core.output_parsers import StrOutputParser
# # from langchain_core.runnables import RunnablePassthrough, RunnableParallel
# # from dotenv import load_dotenv

# # load_dotenv()

# # from embeddings_manager import EmbeddingsManager


# # class RetrievalPipeline:
# #     """
# #     Modern RAG pipeline for Django Todo Project
# #     Supports CODE, THEORY, and DESIGN modes
# #     """

# #     def __init__(self, model_name: str = "llama-3.3-70b-versatile"):
# #         self.embeddings_manager = EmbeddingsManager()
# #         self.llm = ChatGroq(
# #             model_name=model_name,
# #             groq_api_key=os.environ.get("GROQ_API_KEY"),
# #             temperature=0.1,
# #             max_tokens=2048,
# #         )

# #         self.retriever = None
# #         self.rag_chain_code = None
# #         self.rag_chain_theory = None
# #         self.rag_chain_design = None

# #         self.embeddings_manager.load_vector_store()

# #     def setup_retriever(self, search_type: str = "similarity", k: int = 4):
# #         self.retriever = self.embeddings_manager.get_retriever(
# #             search_type=search_type,
# #             k=k,
# #         )

# #     def create_code_prompt(self) -> ChatPromptTemplate:
# #         return ChatPromptTemplate.from_template("""
# # You are an AI assistant strictly for THIS Django Todo project.

# # RULES:
# # - Use ONLY the provided project context.
# # - Follow existing project structure and patterns.
# # - Do NOT invent files, classes, functions, or libraries.
# # - If exact implementation is missing, give a safe improvement.
# # - Output ONLY valid Python/Django code.
# # - No explanations, no markdown.
# # - Add comments ONLY above classes or functions.
# # - Do NOT add inline comments.
# # - Use existing class and function names only.

# # PROJECT CONTEXT:
# # ----------------
# # {context}
# # ----------------

# # USER QUESTION:
# # {question}

# # ANSWER:
# # """)

# #     def create_theory_prompt(self) -> ChatPromptTemplate:
# #         return ChatPromptTemplate.from_template("""
# # You are an AI assistant for THIS Django Todo project only.

# # RULES:
# # - Greet politely when appropriate.
# # - Answer ONLY if related to this project.
# # - If unrelated, say:
# #   "Sorry I can't help with this. Please ask about the Django Todo project."
# # - No numbering.
# # - No code unless explicitly asked.
# # - Keep answers clear and concise.

# # PROJECT CONTEXT:
# # ----------------
# # {context}
# # ----------------

# # USER QUESTION:
# # {question}

# # ANSWER:
# # """)

# #     def create_design_prompt(self) -> ChatPromptTemplate:
# #         return ChatPromptTemplate.from_template("""
# # You are an AI assistant helping design THIS Django Todo project.

# # RULES:
# # - Explain clearly and practically.
# # - Mention files/modules that need changes.
# # - Stay strictly within project scope.
# # - Do NOT generate code unless explicitly asked.
# # - Explain in simple, clear language.
# # - Relate the explanation to THIS Django Todo project.
# # - If exact context is missing, give a safe conceptual explanation.                                              

# # PROJECT CONTEXT:
# # ----------------
# # {context}
# # ----------------

# # USER QUESTION:
# # {question}

# # ANSWER:
# # """)

# #     def setup_chains(self):
# #         if self.retriever is None:
# #             self.setup_retriever()

# #         self.rag_chain_code = (
# #             RunnableParallel({
# #                 "context": self.retriever,
# #                 "question": RunnablePassthrough(),
# #             })
# #             | self.create_code_prompt()
# #             | self.llm
# #             | StrOutputParser()
# #         )

# #         self.rag_chain_theory = (
# #             RunnableParallel({
# #                 "context": self.retriever,
# #                 "question": RunnablePassthrough(),
# #             })
# #             | self.create_theory_prompt()
# #             | self.llm
# #             | StrOutputParser()
# #         )

# #         self.rag_chain_design = (
# #             RunnableParallel({
# #                 "context": self.retriever,
# #                 "question": RunnablePassthrough(),
# #             })
# #             | self.create_design_prompt()
# #             | self.llm
# #             | StrOutputParser()
# #         )

# #     def classify_question(self, question: str) -> str:
# #         q = question.lower()

# #         code_keywords = [
# #             "code", "implement", "update", "create",
# #             "write", "api", "view", "serializer", "model",
# #             "function", "endpoint", "theme", "color",
# #             "css", "style", "template", "html"
# #         ]

# #         design_keywords = [
# #             "architecture", "structure", "improve",
# #             "design", "enhance", "better"
# #         ]

# #         if any(k in q for k in design_keywords):
# #             return "DESIGN"
# #         if any(k in q for k in code_keywords):
# #             return "CODE"

# #         return "THEORY"

# #     def handle_identity_and_greetings(self, question: str) -> str | None:
# #         q = question.lower().strip()

# #         greetings = ["hi", "hello", "hey", "assalam", "assalamu alaikum"]
# #         wellbeing = ["how are you", "how r u", "how are you doing"]
# #         identity = ["who are you", "what are you", "tell me about yourself"]

# #         if any(q == g or q.startswith(g) for g in greetings):
# #             return (
# #                 "Hello! I am an AI assistant dedicated to this Django Todo project. "
# #                 "How can I help you today?"
# #             )

# #         if any(k in q for k in wellbeing):
# #             return (
# #                 "I'm doing well, thank you for asking. "
# #                 "How can I assist you with the Django Todo project?"
# #             )

# #         if any(k in q for k in identity):
# #             return (
# #                 "I am an AI assistant built specifically to help with this Django Todo project. "
# #                 "I assist with backend code, design decisions, and project-related explanations."
# #             )

# #         return None

# #     def query(self, question: str) -> Dict[str, Any]:
# #         fixed_response = self.handle_identity_and_greetings(question)
# #         if fixed_response:
# #             return {
# #                 "answer": fixed_response,
# #                 "sources": [],
# #                 "metadata": {
# #                     "question": question,
# #                     "intent": "SYSTEM",
# #                     "model": self.llm.model_name,
# #                 },
# #             }

# #         if (
# #             self.rag_chain_code is None
# #             or self.rag_chain_theory is None
# #             or self.rag_chain_design is None
# #         ):
# #             self.setup_chains()

# #         intent = self.classify_question(question)

# #         if intent == "CODE":
# #             chain = self.rag_chain_code
# #         elif intent == "DESIGN":
# #             chain = self.rag_chain_design
# #         else:
# #             chain = self.rag_chain_theory

# #         try:
# #             answer = chain.invoke(question)
# #             return {
# #                 "answer": answer,
# #                 "sources": [],
# #                 "metadata": {
# #                     "question": question,
# #                     "intent": intent,
# #                     "model": self.llm.model_name,
# #                 },
# #             }
# #         except Exception as e:
# #             return {
# #                 "answer": f"Error processing query: {str(e)}",
# #                 "sources": [],
# #                 "metadata": {"error": str(e)},
# #             }


# import os
# from typing import Dict, Any

# from dotenv import load_dotenv
# from langchain_groq import ChatGroq
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from langchain_core.runnables import RunnablePassthrough, RunnableParallel

# from embeddings_manager import EmbeddingsManager

# load_dotenv()


# class RetrievalPipeline:
#     """
#     Production-safe RAG pipeline for Django Todo Project
#     Supports CODE, THEORY, DESIGN with strict context control
#     """

#     def __init__(self, model_name: str = "llama-3.3-70b-versatile"):
#         self.embeddings_manager = EmbeddingsManager()

#         self.llm = ChatGroq(
#             model_name=model_name,
#             groq_api_key=os.environ.get("GROQ_API_KEY"),
#             temperature=0.1,
#             max_tokens=2048,
#         )

#         self.retriever = None
#         self.rag_chain_code = None
#         self.rag_chain_theory = None
#         self.rag_chain_design = None

#         self.embeddings_manager.load_vector_store()

#     # ---------------- RETRIEVER ---------------- #

#     def setup_retriever(self, search_type: str = "similarity", k: int = 4):
#         self.retriever = self.embeddings_manager.get_retriever(
#             search_type=search_type,
#             k=k,
#         )

#     # ---------------- PROMPTS ---------------- #

#     def create_code_prompt(self) -> ChatPromptTemplate:
#         return ChatPromptTemplate.from_template("""
# You are an AI code assistant for a Django Todo project.

# RULES:
# - Use ONLY the provided project context
# - Follow existing project structure and patterns
# - Do NOT invent files, classes, functions, or libraries
# - If required files are missing from context, DO NOT generate code

# OUTPUT RULES:
# - Output ONLY valid Python/Django code
# - No explanations
# - No markdown
# - Add comments ONLY above classes or functions
# - Do NOT add inline comments

# PROJECT CONTEXT:
# ----------------
# {context}
# ----------------

# USER QUESTION:
# {question}

# ANSWER:
# """)

#     def create_theory_prompt(self) -> ChatPromptTemplate:
#         return ChatPromptTemplate.from_template("""
# You are an AI Assistant for a Django Todo project.

# RULES:
# - Greet politely if the user greets
# - If user asks "who are you", explain your role for THIS project
# - Answer ONLY questions related to THIS Django Todo project
# - If unrelated, respond:
#   "Sorry, I can only help with questions related to this Django Todo project."
# - Do NOT use numbering
# - Do NOT generate code unless explicitly asked

# PROJECT CONTEXT:
# ----------------
# {context}
# ----------------

# USER QUESTION:
# {question}

# ANSWER:
# """)

#     def create_design_prompt(self) -> ChatPromptTemplate:
#         return ChatPromptTemplate.from_template("""
# You are a senior Django architect.

# RULES:
# - Explain clearly and concisely
# - Mention which files or modules need changes
# - Relate everything to THIS Django Todo project
# - Do NOT generate full code unless explicitly asked

# PROJECT CONTEXT:
# ----------------
# {context}
# ----------------

# USER QUESTION:
# {question}

# ANSWER:
# """)

#     # ---------------- CHAINS ---------------- #

#     def setup_chains(self):
#         if self.retriever is None:
#             self.setup_retriever()

#         self.rag_chain_code = (
#             RunnableParallel({
#                 "context": self.retriever,
#                 "question": RunnablePassthrough(),
#             })
#             | self.create_code_prompt()
#             | self.llm
#             | StrOutputParser()
#         )

#         self.rag_chain_theory = (
#             RunnableParallel({
#                 "context": self.retriever,
#                 "question": RunnablePassthrough(),
#             })
#             | self.create_theory_prompt()
#             | self.llm
#             | StrOutputParser()
#         )

#         self.rag_chain_design = (
#             RunnableParallel({
#                 "context": self.retriever,
#                 "question": RunnablePassthrough(),
#             })
#             | self.create_design_prompt()
#             | self.llm
#             | StrOutputParser()
#         )

#     # ---------------- INTENT CLASSIFICATION ---------------- #

#     def classify_question(self, question: str) -> str:
#         q = question.lower().strip()

#         greetings = ["hi", "hello", "hey", "how are you"]
#         if q in greetings:
#             return "THEORY"

#         if "who are you" in q:
#             return "THEORY"

#         ui_keywords = [
#             "ui", "theme", "color", "css", "style",
#             "frontend", "template", "html", "static"
#         ]

#         code_keywords = [
#             "code", "implement", "add", "update",
#             "create", "api", "view", "serializer",
#             "model", "endpoint"
#         ]

#         design_keywords = [
#             "architecture", "structure", "design",
#             "improve", "enhance", "files"
#         ]

#         if any(k in q for k in design_keywords):
#             return "DESIGN"

#         if any(k in q for k in ui_keywords):
#             return "CODE"

#         if any(k in q for k in code_keywords):
#             return "CODE"

#         return "THEORY"

#     # ---------------- QUERY ---------------- #

#     def query(self, question: str) -> Dict[str, Any]:
#         if not all([self.rag_chain_code, self.rag_chain_theory, self.rag_chain_design]):
#             self.setup_chains()

#         intent = self.classify_question(question)
#         q_lower = question.lower()

#         # Handle greetings
#         if q_lower in ["hi", "hello", "hey"]:
#             return {
#                 "answer": "Hello! How can I assist you with your Django Todo project?",
#                 "sources": [],
#                 "metadata": {"intent": "THEORY"},
#             }

#         if "how are you" in q_lower:
#             return {
#                 "answer": "I'm doing well, thank you. How can I help you with the Django Todo project?",
#                 "sources": [],
#                 "metadata": {"intent": "THEORY"},
#             }

#         if "who are you" in q_lower:
#             return {
#                 "answer": (
#                     "I am an AI Assistant built specifically for your Django Todo project. "
#                     "I help explain the codebase, suggest improvements, and generate safe, "
#                     "context-aware Django code."
#                 ),
#                 "sources": [],
#                 "metadata": {"intent": "THEORY"},
#             }

#         # UI safety check
#         ui_keywords = ["theme", "color", "css", "style", "ui", "frontend"]
#         if intent == "CODE" and any(k in q_lower for k in ui_keywords):
#             if not self.embeddings_manager.has_ui_context():
#                 return {
#                     "answer": (
#                         "Your project context does not include frontend or styling files. "
#                         "To apply a blue and white theme, you need CSS or template files "
#                         "inside a static or templates directory."
#                     ),
#                     "sources": [],
#                     "metadata": {"intent": "THEORY"},
#                 }

#         chain = (
#             self.rag_chain_theory if intent == "THEORY"
#             else self.rag_chain_design if intent == "DESIGN"
#             else self.rag_chain_code
#         )

#         try:
#             answer = chain.invoke(question)
#             return {
#                 "answer": answer,
#                 "sources": [],
#                 "metadata": {
#                     "question": question,
#                     "model": self.llm.model_name,
#                     "intent": intent,
#                 },
#             }

#         except Exception as e:
#             return {
#                 "answer": f"Error processing query: {str(e)}",
#                 "sources": [],
#                 "metadata": {"error": str(e)},
#             }

# mylist = ["a", "b", "a", "c", "c"]
# mylist = list(dict.fromkeys(mylist))
# print(mylist)
