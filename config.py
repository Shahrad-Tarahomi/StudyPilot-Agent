"""Read the user's own Groq configuration from the project directory."""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).with_name(".env"))
MODEL = os.getenv("GROQ_MODEL") or "openai/gpt-oss-120b"
api_key = os.getenv("GROQ_API_KEY", "").strip()
if not api_key:
    raise RuntimeError("Copy .env.example to .env and set GROQ_API_KEY, then restart.")

client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
