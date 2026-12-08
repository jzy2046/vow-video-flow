#!/usr/bin/env python3
"""Pre-commit & pre-publish guardrail checker for vow-video-flow.

Checks:
1. Blocked trademark 2-gram hashes (never stored in plaintext).
2. AI marketing buzzword blacklist in content files.
3. Sensitive secrets / internal IP regexes.
4. Episode storyboard structural & local evidence path checks.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from common import REPO_ROOT, find_blocked_2grams, load_guardrails_config


def iter_repo_files(scan_exts: set[str], ignore_dirs: set[str]) -> list[Path]:
    results: list[Path] = []
    for path in REPO_ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(REPO_ROOT).parts
        if any(part in ignore_dirs for part in rel_parts):
            continue
        if path.suffix.lower() in scan_exts:
            results.append(path)
    return sorted(results)


def main() -> int:
    cfg = load_guardrails_config()
    blocked_hashes = set(cfg.get("blocked_2gram_sha256", []))
    hash_labels = cfg.get("blocked_2gram_labels", {})
    local_blocked = cfg.get("blocked_plaintext_local", [])
    buzzwords = cfg.get("ai_buzzwords_blacklist", [])
    anti_copycat_paths = [p.lower() for p in cfg.get("anti_copycat_visual_blacklist", [])]
    sensitive_patterns = [re.compile(p) for p in cfg.get("sensitive_regexes", [])]
    scan_exts = set(cfg.get("scan_extensions", [".md", ".json", ".srt", ".txt"]))
    ignore_dirs = set(cfg.get("ignore_dirs", [".git", "__pycache__"]))
    buzzword_ignore = set(cfg.get("buzzword_ignore_files", []))
    bounds = cfg.get("duration_bounds_seconds", {"min": 25, "max": 135})

    errors: list[str] = []
    warnings: list[str] = []

    files = iter_repo_files(scan_exts, ignore_dirs)
    for file_path in files:
        rel = file_path.relative_to(REPO_ROOT).as_posix()
        try:
            text = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            warnings.append(f"[WARN] Non-UTF8 file skipped: {rel}")
            continue

        # 1. Blocked 2-grams (pending trademark / forbidden compliance terms; never prints plaintext)
        for line_no, line in enumerate(text.splitlines(), start=1):
            hits = find_blocked_2grams(line, blocked_hashes)
            if hits:
                h_prefix = hits[0][1]
                label = hash_labels.get(h_prefix, "BLOCKED_TERM")
                errors.append(
                    f"[ERROR][{label}] {rel}:{line_no} contains blocked sequence (hash={h_prefix})"
                )
            for word in local_blocked:
                if word and word in line:
                    errors.append(f"[ERROR][LOCAL_BLOCK] {rel}:{line_no} contains locally blocked term")

            # 2. Sensitive secrets / internal IPs
            for pat in sensitive_patterns:
                if pat.search(line):
                    errors.append(f"[ERROR][SENSITIVE] {rel}:{line_no} matched sensitive pattern: {pat.pattern}")

            # 3. AI buzzwords
            if rel not in buzzword_ignore:
                for bw in buzzwords:
                    if bw in line:
                        errors.append(f"[ERROR][AI_BUZZWORD] {rel}:{line_no} contains forbidden buzzword '{bw}'")

    # 4. Validate episode storyboards
    episodes_root = REPO_ROOT / "episodes"
    if episodes_root.exists():
        for ep_dir in sorted(p for p in episodes_root.iterdir() if p.is_dir()):
            sb_file = ep_dir / "storyboard.json"
            if not sb_file.exists():
                warnings.append(f"[WARN] Episode missing storyboard.json: {ep_dir.name}")
                continue
            try:
                sb = json.loads(sb_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"[ERROR][JSON] {sb_file.relative_to(REPO_ROOT).as_posix()}: {exc}")
                continue

            shots = sb.get("shots", [])
            if not shots:
                warnings.append(f"[WARN] {ep_dir.name} storyboard has 0 shots")
                continue

            total_sec = 0.0
            for idx, shot in enumerate(shots, start=1):
                dur = float(shot.get("duration_sec", 0))
                if dur <= 0:
                    errors.append(f"[ERROR][SHOT] {ep_dir.name} shot #{idx} has non-positive duration: {dur}")
                total_sec += dur
                voice = str(shot.get("voice_line", "")).strip()
                if not voice:
                    warnings.append(f"[WARN] {ep_dir.name} shot #{idx} has empty voice_line")
                media = str(shot.get("media_path", "")).strip()
                if media and not media.startswith("["):
                    media_l = media.lower()
                    for blocked_pat in anti_copycat_paths:
                        if blocked_pat in media_l:
                            errors.append(
                                f"[ERROR][ANTI_COPYCAT_UI] {ep_dir.name} shot #{idx} exposes restricted UI/HUD asset '{blocked_pat}': {media}"
                            )
                    if not Path(media).exists():
                        warnings.append(f"[WARN] {ep_dir.name} shot #{idx} media_path not found on disk: {media}")

    # 5. Check render scripts do not embed restricted full-UI/HUD paths
    scripts_dir = REPO_ROOT / "scripts"
    if scripts_dir.exists():
        for py_file in sorted(scripts_dir.glob("*.py")):
            if py_file.name == "check_guardrails.py":
                continue
            py_rel = py_file.relative_to(REPO_ROOT).as_posix()
            for line_no, line in enumerate(py_file.read_text(encoding="utf-8").splitlines(), start=1):
                line_l = line.lower()
                for blocked_pat in anti_copycat_paths:
                    if blocked_pat in line_l:
                        errors.append(
                            f"[ERROR][ANTI_COPYCAT_UI] {py_rel}:{line_no} references restricted UI/HUD asset '{blocked_pat}'"
                        )

            if total_sec < bounds["min"] or total_sec > bounds["max"]:
                warnings.append(
                    f"[WARN] {ep_dir.name} total duration {total_sec:.1f}s outside recommended [{bounds['min']}s, {bounds['max']}s]"
                )

    print(f"Scanned {len(files)} text files across {REPO_ROOT.name}.")
    for w in warnings:
        print(w)
    for e in errors:
        print(e)

    if errors:
        print(f"\nGUARDRAIL FAILED: {len(errors)} error(s), {len(warnings)} warning(s).")
        return 1
    print(f"\nGUARDRAIL PASSED: 0 errors, {len(warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
