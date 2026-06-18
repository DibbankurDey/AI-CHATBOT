import streamlit as st

st.set_page_config(
    page_title="AI PDF Chatbot"
)

st.title("AI PDF Chatbot")

st.write("Step 1")

from rag.pdf_reader import extract_text_from_pdf

st.write("Step 2")

from rag.chunker import create_chunks

st.write("Step 3")

from chatbot.qa_engine import generate_answer

st.write("Step 4")

st.success("All imports working")