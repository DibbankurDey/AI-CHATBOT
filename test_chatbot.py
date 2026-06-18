import os
from dotenv import load_dotenv
from google import genai

from rag.pdf_reader import extract_text_from_pdf
from rag.chunker import create_chunks
from chatbot.qa_engine import generate_answer


# Load environment variables
load_dotenv()

# New Gemini client
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


pdf_path = "data/sample.pdf"

# Extract PDF text
text = extract_text_from_pdf(pdf_path)

print("PDF loaded successfully!")

# Create chunks
chunks = create_chunks(text)

print(f"Created {len(chunks)} chunks")


question = input("Ask a question: ")


# Use first few chunks as context
context = "\n".join(chunks[:5])


# Generate answer
answer = generate_answer(
    question,
    context
)


print("\nAnswer:\n")
print(answer)