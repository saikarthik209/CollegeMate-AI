
import os
import time
from google import genai

def get_ai_response(message):
    start = time.time()

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    print("Sending request to Gemini...", flush=True)

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL"),
        contents=message
    )

    elapsed = time.time() - start

    print(f"Gemini response time: {elapsed:.2f} seconds", flush=True)

    return response.text
