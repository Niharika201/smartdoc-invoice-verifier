
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("API key not found.")
    raise SystemExit(1)

client = genai.Client(api_key=api_key)

print("Available Gemini generation models:\n")

for model in client.models.list():

    name = model.name or ""
    actions = model.supported_actions or []

    if "gemini" in name.lower():
        if "generateContent" in actions:
            print(name)

print("\nModel listing completed.")
