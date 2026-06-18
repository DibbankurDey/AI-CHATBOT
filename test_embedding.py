import os
from dotenv import load_dotenv

from google import genai
from rag.embeddings import get_embedding


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


text = "What is Operating System?"

embedding = get_embedding(text)

print("Embedding Length:", len(embedding))
print("Embedding created successfully!")