"""No real provider credentials are needed to run the suite."""
import os

os.environ["AI_PROVIDER"] = "groq"
os.environ["GROQ_API_KEY"] = "offline-test"
os.environ["HF_HUB_OFFLINE"] = "1"
