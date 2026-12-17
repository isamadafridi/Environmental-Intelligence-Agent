import os
from dotenv import load_dotenv

load_dotenv()

assert os.getenv("GOOGLE_API_KEY"), "Gemini API key missing!"

print("Environment configuration loaded successfully.")
print("Gemini model:", os.getenv("GEMINI_MODEL"))
print("API key loaded:", bool(os.getenv("GOOGLE_API_KEY")))