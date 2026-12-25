"""Read the user's own Groq configuration from the project directory."""
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
import httpx2

load_dotenv(Path(__file__).with_name(".env"))
MODEL = os.getenv("GROQ_MODEL") or "openai/gpt-oss-120b"
api_key = os.getenv("GROQ_API_KEY", "").strip()
if not api_key:
    raise RuntimeError("Copy .env.example to .env and set GROQ_API_KEY, then restart.")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
    max_retries=2,
    timeout=httpx2.Timeout(60.0, connect=10.0),
)
