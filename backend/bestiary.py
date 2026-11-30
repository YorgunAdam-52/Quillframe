from __future__ import annotations

import argparse
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import ctypes
from concurrent.futures import ThreadPoolExecutor, as_completed
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_VERSION = "2.1.2"
HOST = "127.0.0.1"
DDB_ENDPOINT = "https://character-service.dndbeyond.com/character/v5/character/{id}?includeCustomItems=true"

CACHE: Path
_ALL_INDEX = None
_ALL_LOCK = threading.Lock()


def _fetch(url: str, timeout: int = 35) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"Quillframe/{APP_VERSION} (OpenFolder)",
            "Accept": "application/json,text/plain,*/*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _extract_character_id(value: str):
    value = value.strip()
    if value.isdigit() and 4 <= len(value) <= 20:
        return value
    try:
        p = urllib.parse.urlparse(value)
    except Exception:
        return None
    m = re.search(r"/characters/(\d{4,20})(?:/|$)", p.path)
    return m.group(1) if m else None


