from dotenv import load_dotenv
import os

load_dotenv(override=True)

from live_llm import groq

print("Model:", os.getenv("GROQ_MODEL"))

model = groq()

response = model.invoke(
    "Reply with: Groq connection successful"
)

print(response.content)