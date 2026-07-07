"""Tracks which item IDs have already been sent, so re-runs don't repeat news."""
import json
import os

STATE_FILE = os.path.join(os.path.dirname(__file__), "seen.json")
MAX_SEEN = 2000  # cap so the file doesn't grow forever


def load_seen():
    if not os.path.exists(STATE_FILE):
        return set()
    try:
        with open(STATE_FILE, "r") as f:
            return set(json.load(f))
    except Exception:
        return set()


def save_seen(seen_ids):
    trimmed = list(seen_ids)[-MAX_SEEN:]
    with open(STATE_FILE, "w") as f:
        json.dump(trimmed, f)
