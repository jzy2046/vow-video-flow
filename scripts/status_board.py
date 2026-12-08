#!/usr/bin/env python3
"""Display the Season 1 & ongoing episode production status board."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from common import REPO_ROOT, load_json


def main() -> int:
    backlog = load_json(REPO_ROOT / "backlog" / "season1-backlog.json")
    episodes = backlog.get("episodes", [])

    print(f"=== 《{backlog.get('project_public_name', '代号：VOW')}》短视频生产进度板 ({backlog.get('season', 'S1')}) ===\n")
    print(f"{'ID':<6} {'状态':<12} {'受众':<22} {'已验证据':<10} {'标题'}")
    print("-" * 100)

    next_up = None
    for ep in episodes:
        ep_dir = REPO_ROOT / ep["dir"] if ep.get("dir") else None
        status = ep.get("status", "idea")
        if ep_dir and (ep_dir / "episode.json").exists():
            meta = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
            status = meta.get("status", status)

        ev_list = ep.get("evidence", [])
        ok_cnt = sum(1 for p in ev_list if Path(p).exists())
        ev_str = f"{ok_cnt}/{len(ev_list)}"
        print(f"{ep['id']:<6} {status:<12} {ep.get('audience', ''):<22} {ev_str:<10} {ep['title']}")

        if next_up is None and status not in ("published", "retro"):
            next_up = (ep["id"], status, ep["title"])

    print("\n" + "-" * 100)
    if next_up:
        print(f"下一步建议推进：{next_up[0]}（当前状态：{next_up[1]}）—— {next_up[2]}")
        if next_up[1] == "idea":
            print(f"快捷建集命令：python scripts/new_episode.py --from-backlog {next_up[0]}")
    else:
        print("当前季全部已发完！运行 python scripts/mine_daily_commits.py --days 3 挖新日更素材。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
