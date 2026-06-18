import os
from dotenv import load_dotenv
from google import genai

from rag.pdf_reader import extract_text_from_pdf
from rag.chunker import create_chunks
from rag.embeddings import get_embedding
from rag.vector_store import VectorStore


# Load environment variables
load_dotenv()


# Gemini client
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# PDF path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
pdf_path = os.path.join(BASE_DIR, "data", "sample.pdf")


# Extract PDF text
text = extract_text_from_pdf(pdf_path)

print("PDF loaded successfully!")


# Split into chunks
chunks = create_chunks(text)

print(f"Created {len(chunks)} chunks")


# Generate embeddings
embeddings = []

for chunk in chunks:
    embeddings.append(
        get_embedding(chunk)
    )


# Create vector store
store = VectorStore(
    len(embeddings[0])
)


store.add(
    embeddings,
    chunks
)

print("Vector database ready!")


# -------- CHAT LOOP --------

while True:

    question = input(
        "\nAsk Question (type exit): "
    )

    if question.lower() == "exit":
        break


    # Create embedding for question
    query_embedding = get_embedding(question)


    # Search vector database
    results = store.search(query_embedding)


    context = "\n\n".join(results[:3])

    # Gemini prompt
    prompt = f"""
You are an AI assistant.
Answer only using the given context.

Context:
{context}

Question:
{question}
"""


    # Generate answer
    response = client.models.generate_content(
    model="gemini-2.5-flash-lite",
    contents=prompt
)


    print("\nAI Answer:")
    print(response.text)