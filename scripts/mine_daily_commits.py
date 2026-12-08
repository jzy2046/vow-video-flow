#!/usr/bin/env python3
"""Mine recent real dev stories from the main UE5 repo & local Reviews folder.

Outputs a ready-to-pick daily raw material brief to inbox/YYYY-MM-DD.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

from common import (
    REPO_ROOT,
    load_guardrails_config,
    load_paths_config,
    sanitize_blocked_2grams,
)

INTERESTING_KEYWORDS = re.compile(
    r"(fix|bug|crash|lag|perf|卡|崩|修|翻车|漏|隐身|朝向|手感|sync|gc|boss|ui|android|hotupdate|cook|build)",
    re.IGNORECASE,
)
MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".mp4", ".mov", ".utrace"}


def run_git(repo: Path, args: list[str]) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git failed ({proc.returncode}): {proc.stderr.strip()}")
    return proc.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description="Mine recent dev stories into inbox/YYYY-MM-DD.md")
    parser.add_argument("--days", type=int, default=3, help="Look back N days from today (default: 3)")
    parser.add_argument("--since", type=str, default="", help="Override start date (YYYY-MM-DD)")
    parser.add_argument("--until", type=str, default="", help="Override end date (YYYY-MM-DD)")
    parser.add_argument("--out", type=str, default="", help="Custom output markdown path")
    args = parser.parse_args()

    paths_cfg = load_paths_config()
    guard_cfg = load_guardrails_config()
    blocked_hashes = set(guard_cfg.get("blocked_2gram_sha256", []))

    game_repo = Path(paths_cfg["game_repo_path"])
    reviews_dir = Path(paths_cfg["asset_reviews_path"])
    if not game_repo.exists():
        print(f"ERROR: game_repo_path not found: {game_repo}", file=sys.stderr)
        return 1

    today = dt.date.today()
    since_date = dt.date.fromisoformat(args.since) if args.since else today - dt.timedelta(days=args.days)
    until_date = dt.date.fromisoformat(args.until) if args.until else today + dt.timedelta(days=1)

    log_out = run_git(
        game_repo,
        [
            "log",
            f"--since={since_date.isoformat()}",
            f"--until={until_date.isoformat()}",
            "--no-merges",
            "--format=%h\t%ad\t%s",
            "--date=short",
        ],
    )

    commits: list[tuple[str, str, str]] = []
    for line in log_out.splitlines():
        parts = line.split("\t", 2)
        if len(parts) == 3:
            sha, date_str, subj = parts
            subj_clean = sanitize_blocked_2grams(subj, blocked_hashes)
            commits.append((sha, date_str, subj_clean))

    story_candidates = [c for c in commits if INTERESTING_KEYWORDS.search(c[2])]

    # Recent docs touched in the same git window
    docs_out = run_git(
        game_repo,
        [
            "log",
            f"--since={since_date.isoformat()}",
            f"--until={until_date.isoformat()}",
            "--name-only",
            "--pretty=format:",
            "--",
            "docs/*.md",
        ],
    )
    recent_docs = sorted({line.strip() for line in docs_out.splitlines() if line.strip().endswith(".md")})

    # Recent media in Local/Reviews
    cutoff_ts = dt.datetime.combine(since_date, dt.time.min).timestamp()
    recent_media: list[Path] = []
    if reviews_dir.exists():
        for p in reviews_dir.rglob("*"):
            if p.is_file() and p.suffix.lower() in MEDIA_EXTS:
                try:
                    if p.stat().st_mtime >= cutoff_ts:
                        recent_media.append(p)
                except OSError:
                    continue
    recent_media.sort(key=lambda p: p.stat().st_mtime, reverse=True)

    inbox_dir = REPO_ROOT / "inbox"
    inbox_dir.mkdir(parents=True, exist_ok=True)
    out_file = Path(args.out) if args.out else inbox_dir / f"{today.isoformat()}.md"

    lines: list[str] = [
        f"# 日更素材挖矿报告（{since_date.isoformat()} ~ {today.isoformat()}）",
        "",
        f"- 来源主仓：`{game_repo.as_posix()}`",
        f"- 窗口内非合并提交总数：**{len(commits)}** 条，其中高戏剧性/踩坑候选：**{len(story_candidates)}** 条",
        f"- 最近改动文档：**{len(recent_docs)}** 份，新增视觉证据文件：**{len(recent_media)}** 个",
        "",
        "## 1. 最适合拍短视频的踩坑/修复候选（优先挑 1 条开新集）",
        "",
    ]

    if story_candidates:
        for sha, d, subj in story_candidates[:30]:
            lines.append(f"- `{sha}` ({d}) {subj}")
    else:
        lines.append("- （该时间窗口内未匹配到明显关键词，可扩大 `--days` 或翻看下方全量提交）")

    lines.extend(["", "## 2. 最近更新的复盘与设计文档", ""])
    if recent_docs:
        for doc in recent_docs[:25]:
            lines.append(f"- `{(game_repo / doc).as_posix()}`")
    else:
        lines.append("- （无）")

    lines.extend(["", "## 3. 窗口内最新本地截图 / 录屏 / 性能抓包", ""])
    if recent_media:
        for media in recent_media[:30]:
            lines.append(f"- `{media.as_posix()}`")
    else:
        lines.append("- （无新增视觉证据，建议实机录一段 10 秒对比画面）")

    lines.extend(
        [
            "",
            "## 4. 下一步操作",
            "",
            "1. 从上面挑 **1 个最有反差感的小问题**；",
            "2. 运行 `python scripts/new_episode.py --id EPXX --slug <英文短名> --title \"<人话标题>\"` 建集；",
            "3. 填完 `brief.md` 和 `storyboard.json` 后运行 `python scripts/check_guardrails.py` 和 `python scripts/render_roughcut.py`。",
            "",
        ]
    )

    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote daily mining brief: {out_file.as_posix()}")
    print(f"Summary: {len(commits)} commits, {len(story_candidates)} story candidates, {len(recent_media)} media files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
