import os
from dotenv import load_dotenv
from google import genai


load_dotenv(
    dotenv_path=".env"
)

key = os.getenv("GEMINI_API_KEY")

print("API KEY FOUND:", key is not None)


client = genai.Client(
    api_key=key
)


def get_embedding(text):

    result = client.models.embed_content(
        model="gemini-embedding-001",
        contents=text
    )

    return result.embeddings[0].values