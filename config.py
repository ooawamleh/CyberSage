# config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ===========================
# 1. CONFIGURATION
# ===========================
# Now we fetch the keys safely from the environment
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
os.environ["SERPAPI_API_KEY"] = os.getenv("SERPAPI_API_KEY")
VIRUSTOTAL_API_KEY = os.getenv("VIRUSTOTAL_API_KEY")

# Check if keys are loaded (Optional but recommended for debugging)
if not os.environ["GOOGLE_API_KEY"]:
    raise ValueError("❌ GOOGLE_API_KEY is missing from .env file")

# Paths
DRIVE_PATH = "/content/drive/MyDrive/cybersecurity_rag.json"
LOCAL_PATH = "cybersecurity_rag.json"