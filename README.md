# 📚 AI PDF Chatbot

An intelligent document Q&A chatbot powered by **Google Gemini** and **RAG (Retrieval-Augmented Generation)**. Upload any PDF and ask questions — the AI reads, understands, and answers based on the document's content.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?logo=streamlit)
![Gemini](https://img.shields.io/badge/Google%20Gemini-API-yellow?logo=google)

---

## ✨ Features

- **PDF Upload** — Drag-and-drop any PDF directly in the browser
- **Smart Chunking** — Splits text at sentence/word boundaries (no broken words)
- **Vector Search** — Uses FAISS for fast similarity-based retrieval
- **Gemini-Powered Answers** — Generates accurate responses using retrieved context
- **Multi-Model Support** — Switch between Gemini 2.5 Flash, 2.5 Flash Lite, and 2.0 Flash
- **Configurable RAG** — Adjust chunk size, overlap, and number of retrieved chunks via the sidebar
- **Chat History** — Multi-turn conversation with persistent chat bubbles
- **Premium Dark UI** — Glassmorphism design with smooth animations

---

## 🏗️ Architecture

```
AI-PDF-CHATBOT/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .env                    # API key (not committed)
├── rag/
│   ├── pdf_reader.py       # PDF text extraction (PyPDF2)
│   ├── chunker.py          # Smart text chunking with overlap
│   ├── embeddings.py       # Gemini embedding generation
│   └── vector_store.py     # FAISS vector index
├── chatbot/
│   └── qa_engine.py        # Gemini Q&A generation
└── data/
    └── sample.pdf          # Sample PDF for testing
```

### How It Works

```
PDF Upload → Text Extraction → Smart Chunking → Embedding (Gemini)
                                                        ↓
User Question → Query Embedding → FAISS Search → Top-K Chunks → Gemini Answer
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- A [Google Gemini API Key](https://aistudio.google.com/apikey)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/AI-PDF-CHATBOT.git
cd AI-PDF-CHATBOT

# 2. Create a virtual environment
python -m venv venv

# 3. Activate the virtual environment
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# Windows (CMD)
venv\Scripts\activate.bat
# macOS/Linux
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

### Run the App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## 🎮 Usage

1. **Upload a PDF** using the file uploader
2. Wait for the document to be processed (text extraction → chunking → embedding)
3. **Ask questions** in the chat input at the bottom
4. Switch models or adjust RAG settings from the **sidebar**

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit |
| LLM | Google Gemini (2.5 Flash) |
| Embeddings | Gemini Embedding 001 |
| Vector DB | FAISS (Facebook AI Similarity Search) |
| PDF Parsing | PyPDF2 |
| Language | Python 3.10+ |

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
