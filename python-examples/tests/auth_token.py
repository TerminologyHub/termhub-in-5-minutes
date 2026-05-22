import os
from pathlib import Path


TOKEN_PATH = Path(__file__).resolve().parents[1] / "temp_token.txt"


def load_token() -> str:
    """Resolve a bearer token from env vars or the login test's saved token file."""
    token = os.getenv("TERMHUB_TOKEN") or os.getenv("TOKEN")
    if token:
        return token.strip()

    if TOKEN_PATH.exists():
        return TOKEN_PATH.read_text(encoding="utf-8").strip()

    return ""
