# 每日日更 SOP（目标：每天 20~30 分钟稳出一集）

等第一季 11 集「补档成长史」播完（或穿插播放），直接切入**实时开发日更**——主仓库今天踩啥坑，明天短视频就讲啥坑。

## 每日 5 步流转

### Step 1：自动挖矿（1 分钟）
```powershell
python scripts/mine_daily_commits.py --days 2
```
脚本会自动扫 `E:/vow_reign-source` 最近 2 天的 Git 提交、新增复盘文档，以及 `E:/vowreign_assets/Local/Reviews` 新生成的截图/录屏，汇总成 `inbox/YYYY-MM-DD.md`。

### Step 2：人类选 1 个「最有戏剧性」的小坑（2 分钟）
挑选题只看三条标准，满足一条就能拍：
- **反差大**：本来以为很简单，结果踩出离谱 Bug（如 0.5 秒写一次盘卡成 PPT）；
- **画面直观**：有改前/改后对比图、穿模画面、性能火焰图或实机录屏；
- **接得上评论区**：上一集评论区高赞质疑或催更的问题（比如「你们防外挂怎么做的」「手机端卡不卡」）。

### Step 3：AI 建集 + 填事实卡与分镜（5 分钟）
```powershell
# 从 backlog 初始化（第一季补档）
python scripts/new_episode.py --from-backlog EP02

# 或直接按今天的新坑开一集
python scripts/new_episode.py --id EP12 --slug real-bug-slug --title "一句话人话标题"
```
让 AI 结合 `inbox/` 里的真实提交号和截图路径，填好 `brief.md`（事实卡）和 `storyboard.json`（每镜口播 + 画面路径 + 屏幕花字），然后**人类花 3 分钟改口癖**（把不顺口的句子改成你平时说话的腔调）。

### Step 4：硬门禁 + 自动粗剪预览（5 分钟）
```powershell
python scripts/check_guardrails.py
python scripts/render_roughcut.py episodes/EPXX-xxx
```
- `check_guardrails.py` 自动拦违禁词、AI 腔、敏感信息、缺失路径、时长越界；
- `render_roughcut.py` 自动生成 `subtitles.srt`，并用本机 `ffmpeg` 输出 `1080x1920` 竖屏粗剪 MP4 到 `E:/vowreign_assets/Local/VideoFlowOut/`。
- 你只需要看一遍粗剪节奏，再拿手机/麦按 `subtitles.srt` 念一遍真人口播（或后续接入个人声线 TTS），套进剪映微调 BGM 就能直接发。

### Step 5：发完 24 小时复盘反哺下一集（3 分钟）
在当集 `retro.md` 记 4 个数 + 3 条高价值评论：
- 3 秒完播 / 整体完播 / 互动率 / 新增进群或报名内测人数；
- 把评论区骂得最狠、问得最细的 1 个问题，直接丢进下一集当开头钩子——**观众发现自己提的意见真被采纳改进了游戏，口碑和铁粉黏性就是这么滚出来的。**
