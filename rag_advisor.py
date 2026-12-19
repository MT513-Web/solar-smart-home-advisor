import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

def load_knowledge(filepath="knowledge.txt"):
    """Reads the local solar knowledge base."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""

def ask_solar_advisor(question: str, context_summary: str = "") -> str:
    """Answers user questions using Gemini + local knowledge.txt (RAG)."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY not found in .env file."

    knowledge = load_knowledge()
    client = genai.Client(api_key=api_key)

    prompt = f"""You are a helpful Solar Smart Home Advisor for Pakistan.
Answer the user's question clearly, concisely, and practically using the Knowledge Base below.
If the user's calculated system details are provided, tailor your advice to them.

Knowledge Base:
{knowledge}

User's Calculated System Context:
{context_summary if context_summary else "Not calculated yet."}

User Question:
{question}
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"Could not generate response: {e}"