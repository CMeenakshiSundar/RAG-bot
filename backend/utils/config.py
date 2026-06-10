import os
from dotenv import load_dotenv


# ==========================================================
# LOAD ENV VARIABLES
# ==========================================================

load_dotenv()


# ==========================================================
# LLM SETTINGS
# ==========================================================

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")

OLLAMA_MODEL = "granite3.1-moe:1b"

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)


# ==========================================================
# INDEX SETTINGS
# ==========================================================

INDEX_OUTPUT_DIR = os.getenv(
    "INDEX_OUTPUT_DIR",
    "generated_index"
)


# ==========================================================
# RETRIEVAL SETTINGS
# ==========================================================

TOP_K_NODES = int(
    os.getenv("TOP_K_NODES", 5)
)

MIN_CONFIDENCE_SCORE = float(
    os.getenv("MIN_CONFIDENCE_SCORE", 0.45)
)


# ==========================================================
# SECURITY SETTINGS
# ==========================================================

ENABLE_PII_MASKING = (
    os.getenv(
        "ENABLE_PII_MASKING",
        "true"
    ).lower() == "true"
)
# ==========================================================
# APP SETTINGS
# ==========================================================

APP_TITLE = "RAG Chatbot"

VERSION = "1.0.0"