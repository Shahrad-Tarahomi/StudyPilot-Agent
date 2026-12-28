from datetime import datetime


def get_current_time() -> str:
    """Return the current local system time."""

    return datetime.now().strftime("%H:%M:%S")


def get_current_date() -> str:
    """Return the current local system date."""

    return datetime.now().strftime("%Y-%m-%d")