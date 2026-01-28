import streamlit as st
import requests
import time
from typing import List

# Configure page
st.set_page_config(
    page_title="RAG Question Answering",
    page_icon="🤖",
    layout="wide"
)

# API base URL
API_BASE = "http://127.0.0.1:8000"

def upload_document(file) -> bool:
    """Upload document to the RAG API"""
    try:
        files = {"file": (file.name, file, "application/octet-stream")}
        response = requests.post(f"{API_BASE}/upload", files=files)
        return response.status_code == 200
    except Exception as e:
        st.error(f"Error uploading document: {e}")
        return False

def ask_question(question: str) -> dict:
    """Ask question to the RAG API"""
    try:
        response = requests.post(
            f"{API_BASE}/ask",
            json={"question": question}
        )
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Error asking question: {e}")
        return None

def check_api_health() -> bool:
    """Check if the API is running"""
    try:
        response = requests.get(f"{API_BASE}/docs", timeout=5)
        return response.status_code == 200
    except:
        return False

# Header
st.title("🤖 RAG Question Answering System")
st.markdown("Upload documents and ask questions based on their content")

# Check API connection
if not check_api_health():
    st.error("❌ API server is not running! Please start the FastAPI server first:")
    st.code("python -m uvicorn app.main:app --reload")
    st.stop()

st.success("✅ API server is connected!")

# Sidebar for document upload
with st.sidebar:
    st.header("📁 Document Upload")
    
    uploaded_file = st.file_uploader(
        "Choose a PDF or TXT file",
        type=["pdf", "txt"],
        help="Upload documents to build your knowledge base"
    )
    
    if uploaded_file and st.button("📤 Upload Document"):
        with st.spinner("Processing document..."):
            if upload_document(uploaded_file):
                st.success(f"✅ '{uploaded_file.name}' uploaded successfully!")
                st.balloons()
            else:
                st.error("❌ Failed to upload document")
    
    st.markdown("---")
    st.markdown("### 📊 API Info")
    st.markdown(f"- **Endpoint**: `{API_BASE}`")
    st.markdown("- **Rate Limits**:")
    st.markdown("  - Upload: 5/min")
    st.markdown("  - Questions: 10/min")

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("💬 Ask Questions")
    
    # Question input
    # Handle selected question from example buttons
    if "selected_question" in st.session_state:
        default_question = st.session_state.selected_question
        del st.session_state.selected_question  # Clear it after use
    else:
        default_question = ""
    
    question = st.text_input(
        "Enter your question:",
        value=default_question,
        placeholder="e.g., What is the refund policy?",
        key="question_input"
    )
    
    # Ask button
    if st.button("🔍 Ask Question", type="primary"):
        if question.strip():
            with st.spinner("Thinking..."):
                result = ask_question(question)
                
                if result:
                    # Display answer
                    st.subheader("📝 Answer")
                    st.write(result["answer"])
                    
                    # Display sources
                    if result["sources"]:
                        st.subheader("📚 Source Chunks")
                        for i, source in enumerate(result["sources"][:3], 1):  # Show top 3 sources
                            with st.expander(f"Source {i}"):
                                st.text(source)
        else:
            st.warning("⚠️ Please enter a question")

with col2:
    st.header("📋 Quick Actions")
    
    # Example questions
    st.markdown("### 💡 Example Questions")
    example_questions = [
        "What is the main topic?",
        "Summarize the key points",
        "What are the important details?",
        "Explain the concepts mentioned"
    ]
    
    for eq in example_questions:
        if st.button(eq, key=f"example_{eq}"):
            # Store the question in session state before widget instantiation
            if "question_input" not in st.session_state:
                st.session_state.question_input = eq
            else:
                # Use a different approach - set a flag and the question
                st.session_state.selected_question = eq
            st.rerun()
    
    st.markdown("---")
    
    # Clear button
    if st.button("🗑️ Clear Conversation"):
        st.session_state.clear()
        st.rerun()

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Built with ❤️ using FastAPI, FAISS, and Groq"
    "</div>",
    unsafe_allow_html=True
)
