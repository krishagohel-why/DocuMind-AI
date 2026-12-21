
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Initialize Gemini client
client = genai.Client(api_key=api_key)


def ask_ai(context, question, conversation_history=None):

    history_text = ""

    # Include previous conversation
    if conversation_history:
        for message in conversation_history:
            role = message["role"].upper()
            content = message["content"]

            history_text += f"\n{role}: {content}"

    prompt = f"""
    You are DocuMind AI, a helpful PDF assistant.

    Answer questions using the provided PDF document.

    Instructions:
    1. Use the PDF as your primary source.
    2. If information is unavailable in the PDF, say so.
    3. Use previous conversation to understand follow-up questions.
    4. Do not invent facts.
    5. Give clear and beginner-friendly explanations.

    PDF DOCUMENT:
    {context}

    PREVIOUS CONVERSATION:
    {history_text}

    CURRENT QUESTION:
    {question}

    ANSWER:
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text

