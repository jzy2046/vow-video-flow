# VOW Video Flow — AI 协同日更短视频工作流规范

本仓库用于持续维护 **《代号：VOW》** 的抖音连载开发日志，目标：
1. 用真实、踩坑、强养成感的开发日常吃「用 AI 做 UE5 游戏」的自然流量；
2. 持续沉淀高口碑技术/独立开发人设，筛选并积累愿意一起磨手感的硬核 MMO 内测玩家；
3. 把「挖素材 → 写事实卡 → 写分镜 → 门禁检查 → 自动粗剪/字幕 → 数据复盘」做成可每天跑通的半自动/全自动流水线。

---

## 绝对红线（所有 AI 会话必须遵守）

1. **项目对外唯一名称**：统一称 **《代号：VOW》**。**严禁在任何文档、分镜、字幕、标题、代码注释或提交记录中出现任何在审中文商标名**（门禁脚本会自动拦截）。
2. **严格遵守团队称呼、人设与保密边界**：写任何集数的 `brief.md`、`storyboard.json` 或文案前，**必须先读 [docs/persona-and-boundaries.md](docs/persona-and-boundaries.md)**：
   - 讲述者（「我」）：十多年经验老程序员 + 魔兽老团长，对外自称 **「总监」** 或 **「火车王」**（偶尔可自嘲「私下这帮损友甚至喊我宝贝」）；自然把带 AI 军团造 UE5 网游类比成「火车王带野团开荒，AI 天天乱 ADD，我这个总监在后面补课纠偏」；
   - 核心伙伴统一称呼 **「三哥」**（魔兽铁哥们、烧窑厂做手工杯子的手艺人、早年开过网吧怀念通宵砍传奇），保持哥们间亲近口吻；
   - **另外两位伙伴严禁透露或编造任何具体职业、分工和工作细节**，提到团队只用「另外两位老战友 / 魔兽里的哥们」轻描淡写带过，不做任何解释；
   - 基调保持「老网游兄弟的克制热血 + 活人日常感」，绝不端着、不喊口号、不卖惨、不写营销腔。
3. **禁止 AI 营销腔**：严禁出现「赋能、颠覆、降本增效、从0到1、闭环、抓手、赛道、底层逻辑、生态、里程碑、降维打击、重塑」等词汇。全篇用平实、带点自嘲、像跟朋友吐槽一样的活人口语。
4. **禁止一次性成功叙事**：每一集只解决 **1 个真实的小问题**，必须如实交代翻车细节，并在结尾自然留下当时没解决的新问题（或真实现状短板），保持强养成感。
5. **无证据不编造**：所有提交号、报错数字、帧率、耗时、截图/录屏路径必须来自真实仓库（`E:/vow_reign-source`）或本地评审证据（`E:/vowreign_assets/Local/Reviews`）。找不到证据的细节直接标注 `[待补录]`，绝不杜撰。
6. **Git 只收纯文本**：严禁把 `.mp4/.wav/.png/.jpg` 等音视频和图片提交进本仓库。渲染成品统一输出到 `config/paths.json` 指定的本机输出目录（默认 `E:/vowreign_assets/Local/VideoFlowOut`）。
7. **提交与发布前必过门禁**：每次修改或生成新集后，必须运行 `python scripts/check_guardrails.py`，确认 0 Error 才可提交或渲染。

---

## 常用命令（在仓库根目录执行）

```powershell
# 1. 从主游戏仓库自动挖最近 N 天的真实开发素材，生成到 inbox/
python scripts/mine_daily_commits.py --days 3

# 2. 查看整季选题进度板
python scripts/status_board.py

# 3. 新建一集脚手架（支持直接从 backlog 编号初始化，或自定义新集）
python scripts/new_episode.py --id EP02 --slug boar-crabwalk-vfx-crash --title "野猪跳螃蟹步，火球一炸客户端闪退"

# 4. 跑全仓库门禁检查（违禁词 / AI腔 / 敏感信息 / 分镜路径与时长）
python scripts/check_guardrails.py

# 5. 根据某集的 storyboard.json 自动生成 SRT 字幕 + 9:16 竖屏粗剪预览 MP4
python scripts/render_roughcut.py episodes/EP01-ue5-first-package-8-fails
```

---

## 单集标准生命周期

`idea` → `outlined` → `assets_ready` → `scripted` → `voiced` → `assembled` → `reviewed` → `published` → `retro`

- 每次更新某集进展时，同步修改该集 `episode.json` 的 `status` 字段。
- 视频发出 24~48 小时后，在 `retro.md` 记下真实完播率、评论区高频槽点、高价值玩家建议，下一集选题优先回应真实评论，形成「玩家看着一起改」的口碑养成感。
