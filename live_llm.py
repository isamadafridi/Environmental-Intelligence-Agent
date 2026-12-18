
import os
from langchain_groq import ChatGroq


def groq(model=None):
    return ChatGroq(
        model=model or os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        ),
        temperature=0,
    )
