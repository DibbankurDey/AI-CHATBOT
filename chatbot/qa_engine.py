import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()


def generate_answer(question, context, model="gemini-1.5-flash", max_retries=3):

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    prompt = f"""You are an AI assistant. Answer only using the given context.

Context:
{context}

Question:
{question}
"""

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt
            )
            return response.text
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = 10 * (attempt + 1)
                print(f"Rate limited. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise e