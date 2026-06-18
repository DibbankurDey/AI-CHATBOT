import os
import tempfile
import streamlit as st
from dotenv import load_dotenv

# Import our RAG modules
from rag.pdf_reader import extract_text_from_pdf
from rag.chunker import create_chunks
from rag.embeddings import get_embedding
from rag.vector_store import VectorStore

# Load environment variables
load_dotenv()

# Ensure Gemini API key is configured
api_key = os.getenv("GEMINI_API_KEY")

# Set up Page Config
st.set_page_config(
    page_title="PDF AI Chatbot",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Dark Glassmorphism Styling
st.markdown("""
<style>
    /* Google Font Import */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    /* Main Layout Styling */
    html, body, [class*="css"], p, span, div, li, label {
        font-family: 'Outfit', sans-serif;
        font-size: 1.4rem !important;
    }
    
    .stApp {
        background: radial-gradient(circle at 50% 50%, #121824 0%, #080b11 100%);
        color: #e2e8f0;
    }
    
    /* Custom Title */
    .app-title {
        font-weight: 800;
        background: linear-gradient(135deg, #38bdf8 0%, #a855f7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        margin-bottom: 0.2rem;
        text-align: center;
        letter-spacing: -0.05em;
    }
    
    .app-subtitle {
        text-align: center;
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
        font-weight: 300;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.8) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
    }
    
    /* Chat message area glassmorphism */
    .stChatMessage {
        background-color: rgba(30, 41, 59, 0.4) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        margin-bottom: 0.8rem !important;
        backdrop-filter: blur(8px);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    /* User chat bubble */
    .stChatMessage[data-testid="stChatMessageUser"] {
        background-color: rgba(124, 58, 237, 0.15) !important;
        border-color: rgba(124, 58, 237, 0.3) !important;
    }
    
    /* Success / Info alerts styling */
    div[data-testid="stAlert"] {
        background-color: rgba(30, 41, 59, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 12px;
        color: #e2e8f0;
    }
    
    /* Primary buttons */
    .stButton>button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 10px rgba(99, 102, 241, 0.3) !important;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 15px rgba(99, 102, 241, 0.5) !important;
    }
</style>
""", unsafe_allow_html=True)

# Application Header
st.markdown('<div class="app-title">PDF Intelligence Chatbot</div>', unsafe_allow_html=True)
st.markdown('<div class="app-subtitle">Upload a document and query its contents instantly using Gemini-2.0-Flash</div>', unsafe_allow_html=True)

# Check for API Key in the environment
if not api_key:
    st.warning("⚠️ GEMINI_API_KEY is missing from environment variables or .env file. Please enter it in the sidebar to run the chatbot.")

# Session State Initialization
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "processed_file_name" not in st.session_state:
    st.session_state.processed_file_name = None

# Sidebar Controls
with st.sidebar:
    st.image("https://img.icons8.com/gradient/100/database.png", width=70)
    st.title("Settings")
    
    # Custom API Key Input if not in environment
    if not api_key:
        api_key_input = st.text_input("Enter GEMINI_API_KEY:", type="password")
        if api_key_input:
            os.environ["GEMINI_API_KEY"] = api_key_input
            api_key = api_key_input
            st.success("API key loaded for this session!")
            st.rerun()
            
    st.markdown("---")
    st.subheader("Model Selection")
    
    selected_model = st.selectbox(
        "Gemini Model",
        options=[
            "gemini-2.5-flash",
            "gemini-2.5-flash-lite",
            "gemini-2.0-flash",
        ],
        index=0,
        help="Switch models if you hit rate limits on one."
    )
    
    st.markdown("---")
    st.subheader("RAG Configurations")
    
    chunk_size = st.slider("Chunk Size (characters)", min_value=100, max_value=1500, value=500, step=50)
    overlap = st.slider("Chunk Overlap (characters)", min_value=0, max_value=400, value=100, step=10)
    top_k = st.slider("Number of retrieved chunks (k)", min_value=1, max_value=8, value=3)
    
    st.markdown("---")
    if st.button("Clear Conversation"):
        st.session_state.chat_history = []
        st.success("Chat history cleared!")
        st.rerun()

# Document Upload Area
uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

if uploaded_file is not None:
    # Check if this is a new file or if chunking configs changed
    file_identifier = f"{uploaded_file.name}_{chunk_size}_{overlap}"
    
    if st.session_state.processed_file_name != file_identifier:
        with st.status("Reading and embedding document...", expanded=True) as status:
            try:
                # Save uploaded file to temp file to read via PdfReader
                status.write("Saving temporary file...")
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_path = tmp_file.name

                status.write("Extracting text from PDF...")
                text = extract_text_from_pdf(tmp_path)
                
                # Clean up temp file
                os.unlink(tmp_path)

                if not text.strip():
                    status.update(label="Failed to extract text. Is it an image-only PDF?", state="error")
                    st.error("No extractable text found in this PDF.")
                else:
                    status.write("Creating chunks...")
                    chunks = create_chunks(text, chunk_size=chunk_size, overlap=overlap)
                    status.write(f"Generated {len(chunks)} chunks.")
                    
                    status.write("Computing vector embeddings via Gemini...")
                    embeddings = []
                    for i, chunk in enumerate(chunks):
                        embedding = get_embedding(chunk)
                        embeddings.append(embedding)
                        
                    status.write("Initializing vector index...")
                    vector_store = VectorStore(len(embeddings[0]))
                    vector_store.add(embeddings, chunks)
                    
                    # Store in session state
                    st.session_state.vector_store = vector_store
                    st.session_state.processed_file_name = file_identifier
                    
                    status.update(label="PDF successfully embedded and indexed!", state="complete", expanded=False)
                    st.success(f"Successfully processed '{uploaded_file.name}' into {len(chunks)} searchable chunks.")
            except Exception as e:
                status.update(label="Failed to index PDF.", state="error")
                st.error(f"Error details: {e}")
                
                # Write error to file for AI to read
                import traceback
                with open("error.log", "w") as f:
                    f.write(traceback.format_exc())

# Chat Section
if st.session_state.vector_store is not None:
    st.markdown("---")
    st.subheader("💬 Ask anything about the document:")
    
    # Display Chat History
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])
            
    # Handle user query
    if user_query := st.chat_input("Ask a question about the PDF..."):
        # Display user message
        with st.chat_message("user"):
            st.write(user_query)
            
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        
        with st.spinner("Searching document & generating answer..."):
            try:
                # 1. Embed query
                query_emb = get_embedding(user_query)
                
                # 2. Search FAISS index
                retrieved_chunks = st.session_state.vector_store.search(query_emb, k=top_k)
                
                # 3. Formulate context
                context = "\n\n".join(retrieved_chunks)
                
                # 4. Generate answer from Gemini directly
                from google import genai
                client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
                prompt = f"""You are an AI assistant. Answer only using the given context.

Context:
{context}

Question:
{user_query}
"""
                response = client.models.generate_content(
                    model=selected_model,
                    contents=prompt
                )
                answer = response.text
                
                # Display response
                with st.chat_message("assistant"):
                    st.write(answer)
                    
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
            except Exception as e:
                st.error(f"Failed to generate answer. Error: {e}")
else:
    if uploaded_file is None:
        st.info("💡 Please upload a PDF file to begin asking questions.")
