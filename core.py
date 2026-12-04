"""Core logic for the budget tracker. No printing and no command-line code."""

import json
from pathlib import Path


def load_expenses(path):
    """Return the list of expenses stored in the JSON file at path.

    Returns an empty list if the file does not exist yet.
    Raises ValueError if the file is not valid JSON.
    """
    path = Path(path)
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise ValueError(f"{path} is not valid JSON")
