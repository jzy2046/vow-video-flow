#!/usr/bin/env python3
"""Scaffold a new episode folder from backlog or custom arguments."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from common import REPO_ROOT, load_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new episode directory with brief, storyboard, and retro templates.")
    parser.add_argument("--from-backlog", type=str, default="", help="Backlog episode ID (e.g. EP02)")
    parser.add_argument("--id", dest="ep_id", type=str, default="", help="Custom episode ID (e.g. EP12)")
    parser.add_argument("--slug", type=str, default="", help="ASCII kebab-case slug")
    parser.add_argument("--title", type=str, default="", help="Human colloquial episode title")
    parser.add_argument("--audience", type=str, default="双吃（AI圈 + MMO玩家）", help="Target audience tag")
    args = parser.parse_args()

    backlog_path = REPO_ROOT / "backlog" / "season1-backlog.json"
    backlog = load_json(backlog_path)
    entry = None

    if args.from_backlog:
        for item in backlog.get("episodes", []):
            if item["id"].upper() == args.from_backlog.upper():
                entry = item
                break
        if entry is None:
            print(f"ERROR: backlog ID not found: {args.from_backlog}", file=sys.stderr)
            return 1
        ep_id = entry["id"]
        slug = entry["slug"]
        title = entry["title"]
        audience = entry.get("audience", args.audience)
        date_range = entry.get("date_range", dt.date.today().isoformat())
        hook = entry.get("one_line_hook", "")
        evidence = entry.get("evidence", [])
        commits = entry.get("commits", [])
        next_problem = entry.get("next_problem", "")
        comment_prompt = entry.get("comment_prompt", "")
    else:
        if not (args.ep_id and args.slug and args.title):
            print("ERROR: provide either --from-backlog EPXX OR all of --id, --slug, --title", file=sys.stderr)
            return 1
        ep_id = args.ep_id.upper()
        slug = args.slug.strip().lower().replace(" ", "-")
        title = args.title.strip()
        audience = args.audience
        date_range = dt.date.today().isoformat()
        hook = "[待填：一句话反差钩子]"
        evidence = []
        commits = []
        next_problem = "[待填：这一步修完后暴露出来的新问题]"
        comment_prompt = "[待填：抛给评论区讨论或筛内测玩家的问题]"

    ep_dir = REPO_ROOT / "episodes" / f"{ep_id}-{slug}"
    if ep_dir.exists():
        print(f"ERROR: episode directory already exists: {ep_dir}", file=sys.stderr)
        return 1
    ep_dir.mkdir(parents=True, exist_ok=False)

    ep_meta = {
        "id": ep_id,
        "slug": slug,
        "project_public_name": "代号：VOW",
        "date_range": date_range,
        "title": title,
        "audience": audience,
        "status": "outlined",
        "created_at": dt.date.today().isoformat(),
        "commits": commits,
        "evidence": evidence,
        "next_problem": next_problem,
        "comment_prompt": comment_prompt,
    }
    (ep_dir / "episode.json").write_text(json.dumps(ep_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ev_lines = "\n".join(f"- `{p}`" for p in evidence) if evidence else "- `[待补真实截图/录屏/文档路径]`"
    brief_md = f"""# {ep_id}｜{title}

- **对应时间**：{date_range}
- **目标受众**：{audience}
- **一句话钩子**：{hook}
- **防抄袭与支柱自查**（详见 `docs/anti-copycat-and-pillars.md`）：归属支柱（①宏大世界氛围 / ②人物与阵营塑造 / ③通用AI研发工程）；UE5 实机必须【关闭 HUD 纯净视角】或【大场景/角色特写/通用动作】，严禁整屏露出定制 UI 或完整数值规则。
- **人设自查**（详见 `docs/persona-and-boundaries.md`）：自称「总监 / 火车王」（偶尔自嘲损友喊「宝贝」），老程序员+魔兽老团长带 AI 乱 ADD 开荒口吻；核心哥们统一称「三哥」；另外两位老战友只轻描淡写带过，绝不写职业与分工。

## 1. 当时想干嘛
[写清楚当时有多天真、本来只想干一件什么小事]

## 2. AI 怎么翻车的 / 踩了什么具体坑
[写 1~2 个带真实数字、报错码或奇葩画面的具体坑]

## 3. 我们学了什么新知识把它掰回来的
[用人话讲清核心解法，不念枯燥代码]

## 4. 手头真实证据（截图 / 录屏 / 日志 / 代码）
{ev_lines}

## 5. 当时没解决的新问题（自然引出下一集）
{next_problem}

## 6. 评论区抛什么问题
{comment_prompt}
"""
    (ep_dir / "brief.md").write_text(brief_md, encoding="utf-8")

    storyboard = {
        "episode_id": ep_id,
        "title": title,
        "public_name": "代号：VOW",
        "bgm_note": "轻快略带自嘲节奏，口播时压低 -18dB",
        "shots": [
            {
                "shot_id": "S01",
                "duration_sec": 4.0,
                "headline": "开头反差钩子",
                "visual_note": "贴最炸裂的翻车现场/离谱数字特写",
                "media_path": "",
                "voice_line": hook,
                "sfx": "短促卡顿/报错提示音",
            },
            {
                "shot_id": "S02",
                "duration_sec": 12.0,
                "headline": "当时想得太简单",
                "visual_note": "展示主界面/早期画面或计划",
                "media_path": "",
                "voice_line": "[待填：当时本来只想干一件什么小事]",
                "sfx": "",
            },
            {
                "shot_id": "S03",
                "duration_sec": 22.0,
                "headline": "翻车实锤现场",
                "visual_note": "切换真实报错日志 / 抓包图 / 对比截图",
                "media_path": "",
                "voice_line": "[待填：AI 到底怎么把事情干崩的]",
                "sfx": "",
            },
            {
                "shot_id": "S04",
                "duration_sec": 20.0,
                "headline": "被迫补课掰回来",
                "visual_note": "展示修完后的正常实机画面或安检脚本",
                "media_path": "",
                "voice_line": "[待填：学了什么具体知识才把它掰回来]",
                "sfx": "",
            },
            {
                "shot_id": "S05",
                "duration_sec": 10.0,
                "headline": "新坑 + 评论区见",
                "visual_note": "切出下一个还没修的怪画面 + 结尾字幕问题",
                "media_path": "",
                "voice_line": f"本来以为稳了，结果{next_problem} {comment_prompt}",
                "sfx": "",
            },
        ],
    }
    (ep_dir / "storyboard.json").write_text(json.dumps(storyboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    retro_md = f"""# {ep_id} 发布复盘（发出 24~48 小时后填写）

- **发布日期**：
- **抖音标题**：
- **3 秒留存率**：
- **整体完播率**：
- **点赞 / 评论 / 收藏 / 转发**：
- **新增内测咨询 / 进群人数**：

## 评论区高价值吐槽与建议（直接喂给下一集选题）
1. 
2. 
3. 

## 下一集要改什么（节奏 / 画面 / 话题）
- 
"""
    (ep_dir / "retro.md").write_text(retro_md, encoding="utf-8")

    # Sync backlog entry if initialized from backlog
    if entry is not None:
        entry["status"] = "outlined"
        entry["dir"] = ep_dir.relative_to(REPO_ROOT).as_posix()
        backlog["updated_at"] = dt.date.today().isoformat()
        backlog_path.write_text(json.dumps(backlog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Created episode scaffold: {ep_dir.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
