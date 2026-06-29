import os
from dotenv import load_dotenv

# Load local .env file if it exists
load_dotenv()

def get_gemini_api_key() -> str:
    """Retrieves the API key from local environment variables."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "API Key missing! Please set GEMINI_API_KEY or GOOGLE_API_KEY "
            "in your environment or a local .env file."
        )
    return api_key