import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "DevPilot AI"

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5-coder:1.5b"
)

SUPPORTED_LANGUAGES = [
    "Python",
    "Java",
    "HTML",
]