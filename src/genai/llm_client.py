
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq


load_dotenv()


def create_llm():
    """
    Create and return the Groq chat model.
    """

    api_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("GROQ_MODEL")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing. Add it to your .env file."
        )

    if not model_name:
        raise ValueError(
            "GROQ_MODEL is missing. Add an available model ID to your .env file."
        )

    llm = ChatGroq(
        model=model_name,
        temperature=0.2,
        api_key=api_key,
        timeout=30,
        max_retries=2
    )

    return llm
