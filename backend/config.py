import os
from dotenv import load_dotenv

# Load environment variables from the .env file in the root directory
load_dotenv()

# Get the Gemini API key from the environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Optional: Add a check to ensure the key was loaded
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Please set it in your .env file.")