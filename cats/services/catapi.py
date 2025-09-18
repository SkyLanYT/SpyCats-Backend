import os
import time
import requests

CAT_API_URL = os.getenv("CAT_API_URL", "https://api.thecatapi.com/v1/breeds")
CAT_API_KEY = os.getenv("CAT_API_KEY")

_cache = {"names": None, "ts": 0, "ttl": 3600}  # 1 hour


def _headers():
    h = {"Accept": "application/json"}
    if CAT_API_KEY:
        h["x-api-key"] = CAT_API_KEY
    return h


def fetch_breed_names():
    now = time.time()
    if _cache["names"] and now - _cache["ts"] < _cache["ttl"]:
        return _cache["names"]
    resp = requests.get(CAT_API_URL, headers=_headers(), timeout=10)
    resp.raise_for_status()
    data = resp.json()
    names = {item.get("name", "").strip().lower() for item in data if item.get("name")}
    _cache.update({"names": names, "ts": now})
    return names


def is_valid_breed(name: str) -> bool:
    if not name:
        return False
    return name.strip().lower() in fetch_breed_names()
