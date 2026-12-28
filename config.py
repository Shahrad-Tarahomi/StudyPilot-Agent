"""Provider settings shared by the chat, tutor and summarizer."""
import os
from pathlib import Path

import httpx2
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).with_name(".env"))

ENDPOINTS = {
    "groq": "https://api.groq.com/openai/v1",
    "gapgpt": "https://api.gapgpt.ir/v1",
}


def settings(env):
    name = env.get("AI_PROVIDER", "groq").strip().lower()
    if name not in ENDPOINTS:
        raise ValueError("AI_PROVIDER must be groq or gapgpt")
    prefix = name.upper()
    key = env.get(prefix + "_API_KEY", "").strip()
    model = env.get(prefix + "_MODEL", "").strip()
    if name == "groq" and not model:
        model = "openai/gpt-oss-120b"
    if not key or not model:
        raise RuntimeError(f"Set {prefix}_API_KEY and {prefix}_MODEL in .env")
    return name, model, key


PROVIDER, MODEL, api_key = settings(os.environ)
client = OpenAI(
    api_key=api_key,
    base_url=ENDPOINTS[PROVIDER],
    max_retries=0,  # The request wrapper owns retries.
    timeout=httpx2.Timeout(120.0, connect=10.0),
)
