from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_paths_config() -> dict[str, Any]:
    base = load_json(REPO_ROOT / "config" / "paths.json")
    local_file = REPO_ROOT / "config" / "paths.local.json"
    if local_file.exists():
        local_cfg = load_json(local_file)
        base.update(local_cfg)
    return base


def load_guardrails_config() -> dict[str, Any]:
    base = load_json(REPO_ROOT / "config" / "guardrails.json")
    local_file = REPO_ROOT / "config" / "guardrails.local.json"
    if local_file.exists():
        local_cfg = load_json(local_file)
        for key in ("blocked_2gram_sha256", "ai_buzzwords_blacklist", "sensitive_regexes"):
            if key in local_cfg and isinstance(local_cfg[key], list):
                base.setdefault(key, []).extend(local_cfg[key])
        if "blocked_plaintext_local" in local_cfg:
            base["blocked_plaintext_local"] = local_cfg["blocked_plaintext_local"]
    return base


def find_blocked_2grams(text: str, blocked_hashes: set[str]) -> list[tuple[int, str]]:
    """Return list of (char_index, sha256_prefix) for any blocked 2-char sequence."""
    hits: list[tuple[int, str]] = []
    if not blocked_hashes or len(text) < 2:
        return hits
    for idx in range(len(text) - 1):
        pair = text[idx : idx + 2]
        digest = hashlib.sha256(pair.encode("utf-8")).hexdigest()
        if digest in blocked_hashes:
            hits.append((idx, digest[:10]))
    return hits


def sanitize_blocked_2grams(text: str, blocked_hashes: set[str], replacement: str = "《代号：VOW》") -> str:
    """Replace any blocked 2-char sequence in raw mined logs/commits before saving to inbox."""
    if not blocked_hashes or len(text) < 2:
        return text
    out: list[str] = []
    idx = 0
    n = len(text)
    while idx < n:
        if idx + 1 < n:
            pair = text[idx : idx + 2]
            if hashlib.sha256(pair.encode("utf-8")).hexdigest() in blocked_hashes:
                out.append(replacement)
                idx += 2
                continue
        out.append(text[idx])
        idx += 1
    return "".join(out)
