
import os

from dotenv import find_dotenv, load_dotenv
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

env_file = find_dotenv(usecwd=True)

if env_file:
    load_dotenv(env_file, override=False)


# ============================================================
# API KEYS AND CONFIGURATION
# ============================================================

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
AVIATION_STACK_API_KEY = os.getenv("AVIATION_STACK_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

LLM_MODEL = os.getenv(
    "LLM_MODEL", "gemini-3.7-flash"
).strip().strip('"').strip("'")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL", "llama-3.3-70b-versatile"
).strip()


# ============================================================
# LLM INITIALIZATION
# ============================================================

def get_llm():

    model = LLM_MODEL.lower()

    # --------------------------------------------------------
    # GOOGLE GEMINI
    # --------------------------------------------------------

    if model.startswith("gemini"):

        if not GOOGLE_API_KEY:
            raise ValueError(
                "GOOGLE_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        return ChatGoogleGenerativeAI(
            model=LLM_MODEL,
            google_api_key=GOOGLE_API_KEY,
            temperature=0
        )

    # --------------------------------------------------------
    # GROQ / LLAMA
    # --------------------------------------------------------

    elif model.startswith("llama"):

        if not GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        return ChatGroq(
            model=LLM_MODEL,
            groq_api_key=GROQ_API_KEY,
            temperature=0
        )

    # --------------------------------------------------------
    # UNSUPPORTED MODEL
    # --------------------------------------------------------

    else:
        raise ValueError(
            f"Unsupported LLM_MODEL: {LLM_MODEL}. "
            "Supported providers: Gemini and Groq/Llama."
        )
