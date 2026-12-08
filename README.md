# vow-video-flow

**《代号：VOW》** 抖音连载开发日志的长期自动化生产与复盘仓库。

定位很单纯：
- **不装大厂、不吹牛、不玩「AI 一句话做游戏」的标题党**；
- 每天从真实游戏工程（`E:/vow_reign-source`）和本地测试/评审证据里挖一个真实的小坑，讲清楚「当时想干嘛 → AI 怎么翻车 → 学了什么掰回来 → 还留着什么新坑」；
- 用这套可复用的脚本与分镜流程，把口碑账户打磨成可以**持续日更、数据驱动迭代、同时筛选核心 MMO 内测玩家**的生产线。

## 目录结构

```text
vow-video-flow/
├── AGENTS.md                       # 给所有未来 AI 会话的红线与操作规范
├── config/
│   ├── paths.json                  # 主游戏仓库、评审素材目录、本地渲染输出目录
│   └── guardrails.json             # 商标哈希拦截、AI营销腔黑名单、敏感信息正则
├── docs/
│   ├── anti-copycat-and-pillars.md # 防抄袭保密红线（禁露定制UI/数值）与三大安全内容支柱（必读）
│   ├── persona-and-boundaries.md   # 团队真实人设、老团长视角与严格保密边界（写稿必读）
│   ├── voice-and-style.md          # 口碑账号调性宪法（活人味标准 & 反AI味清单）
│   ├── daily-workflow.md           # 每日 20 分钟日更 SOP（从挖坑到复盘）
│   ├── season1-growth-map.md       # 第一季 11 集真实成长素材地图（2026-10-09 ~ 12-08）
│   └── metrics-and-beta-funnel.md  # 数据复盘模板 & 核心内测玩家筛选漏斗
├── backlog/
│   └── season1-backlog.json        # 结构化选题池（可被脚本直接读写、排期、新建集）
├── episodes/
│   └── EP01-ue5-first-package-8-fails/   # 首集完整示范（episode.json / brief / storyboard / srt / retro）
├── inbox/                          # 每日脚本自动从游戏仓挖出的原始开发素材草稿
└── scripts/
    ├── mine_daily_commits.py       # 挖矿：扫主仓 Git 提交、新增文档、最新截图/录屏
    ├── new_episode.py              # 开新集：一键生成单集全套文件骨架
    ├── check_guardrails.py         # 门禁：违禁词、AI腔、敏感信息、分镜素材存在性校验
    ├── render_roughcut.py          # 粗剪：storyboard.json -> SRT 字幕 + ffmpeg 9:16 竖屏预览
    └── status_board.py             # 看板：一行看全季状态、缺素材项、下集推荐
```

## 快速开始

```powershell
# 1. 查看当前全季选题与进度
python scripts/status_board.py

# 2. 从主游戏仓库自动挖最近 3 天的真实开发事件（输出到 inbox/）
python scripts/mine_daily_commits.py --days 3

# 3. 跑发布前硬门禁（任何提交/渲染前必跑）
python scripts/check_guardrails.py

# 4. 为 EP01 自动生成字幕并合成 9:16 竖屏粗剪预览 MP4（输出到 E:/vowreign_assets/Local/VideoFlowOut）
python scripts/render_roughcut.py episodes/EP01-ue5-first-package-8-fails

# 5. 从 backlog 一键初始化下一集（例如 EP02）
python scripts/new_episode.py --from-backlog EP02
```

## 路线图（持续迭代方向）

- **阶段 1（已完成）**：真实素材挖矿 + 结构化选题池 + 门禁拦截 + 分镜转 SRT + ffmpeg 自动粗剪预览。
- **阶段 2（下一轮迭代）**：接入个人声音克隆 / TTS 自动配音（配 `storyboard.json` 里的 `voice_line`）与自动按语速反推镜头时长。
- **阶段 3（规模日更）**：接入背景音 Ducking 自动压低、动态报错截图缩放（Ken Burns）、自动生成抖音封面图与评论区复盘入库。
