import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")

print("Model selected:", model_name)

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(api_version="v1")
)

try:
    response = client.models.generate_content(
        model=model_name,
        contents="Say hello in one sentence."
    )

    print("\nGemini response:")
    print(response.text)

except Exception as e:
    print("\nERROR:")
    print(e)

finally:
    client.close()