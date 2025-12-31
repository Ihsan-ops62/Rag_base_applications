from datetime import datetime

import streamlit as st
from retrieval_pipeline import RetrievalPipeline
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(
    page_title="Django Todo RAG Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Django Todo RAG Assistant")
st.markdown("""
AI-powered assistant for Django Project

• Automatically detects **CODE / THEORY / DESIGN** questions  
• Uses your **Todo project code** (RAG)  
• Examiner-friendly and production-ready  
""")
@st.cache_resource
def load_rag():
    return RetrievalPipeline(model_name="llama-3.3-70b-versatile")

rag = load_rag()

st.sidebar.header("⚙️ Controls")

st.sidebar.info(
    " Intent Detection: \n"
    " Code \n"
    " Theory \n"
    " Design \n"
)

if st.sidebar.button("🧹 Clear Chat"):
    st.session_state.messages = []

def export_txt(messages):
    text = ""
    for msg in messages:
        text += f"{msg['role'].upper()}:\n{msg['content']}\n\n"
    return text


def export_pdf(messages):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    story = []

    for msg in messages:
        story.append(
            Paragraph(
                f"<b>{msg['role'].upper()}</b>: {msg['content']}",
                styles["Normal"]
            )
        )

    doc.build(story)
    buffer.seek(0)
    return buffer


st.sidebar.markdown("---")
if st.sidebar.button("📄 Export Chat (TXT)"):
    st.download_button(
        "Download TXT",
        export_txt(st.session_state.get("messages", [])),
        file_name="rag_chat.txt",
        mime="text/plain",
    )

if st.sidebar.button("📕 Export Chat (PDF)"):
    st.download_button(
        "Download PDF",
        export_pdf(st.session_state.get("messages", [])),
        file_name="rag_chat.pdf",
        mime="application/pdf",
    )
if "messages" not in st.session_state:
    st.session_state.messages = []

# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("intent") == "CODE":
            st.code(msg["content"], language="python")
        else:
            st.markdown(msg["content"])

question = st.chat_input("Ask about your Django Todo project...")

if question:
    # Get current time in HH:MM format
    user_time = datetime.now().strftime("%H:%M")

    # User message
    st.session_state.messages.append({
        "role": "user",
        "content": question,
        "time": user_time
    })

    with st.chat_message("user"):
        st.markdown(question)
        st.markdown(f"<div style='text-align: left; color: gray; font-size: small'>{user_time}</div>", unsafe_allow_html=True)

    # Assistant response
    with st.chat_message("assistant"):
        # Call RAG model
        result = rag.query(question)
        answer = result.get("answer", "")
        intent = result.get("metadata", {}).get("intent", "THEORY")

        # Assistant time
        assistant_time = datetime.now().strftime("%H:%M")

        # Render answer
        if intent == "CODE":
            st.code(answer, language="python")
        else:
            st.markdown(answer)

        st.markdown(f"<div style='text-align: right; color: gray; font-size: small'>{assistant_time}</div>", unsafe_allow_html=True)

    # Save assistant message
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "intent": intent,
        "time": assistant_time
    })