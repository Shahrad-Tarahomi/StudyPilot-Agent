"""Bounded retries for provider requests without logging prompts or keys."""
import math
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from openai import APIConnectionError, APIStatusError


def retry_delay(value, fallback):
    if not value:
        return fallback
    try:
        seconds = float(value)
    except ValueError:
        try:
            when = parsedate_to_datetime(value)
            seconds = (when - datetime.now(timezone.utc)).total_seconds()
        except (ValueError, TypeError, OverflowError):
            return fallback
    return max(1, seconds) if math.isfinite(seconds) else fallback


def complete(client, **options):
    for attempt in range(3):
        try:
            return client.chat.completions.create(**options)
        except (APIStatusError, APIConnectionError) as error:
            status = getattr(error, "status_code", None)
            if attempt == 2 or status not in (None, 408, 429, 500, 502, 503, 504):
                raise
            response = getattr(error, "response", None)
            header = response.headers.get("retry-after") if response is not None else None
            delay = retry_delay(header, (10 if status == 429 else 1) * 2**attempt)
            if delay > 90:
                raise
            print(f"[StudyPilot] transient error {status}, retrying in {delay:.1f}s")
            time.sleep(delay)
