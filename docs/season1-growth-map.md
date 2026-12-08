# 第一季成长素材地图（《代号：VOW》2026-10-09 ~ 12-08）

本表沉淀自项目主仓 60 天、3,882 次真实提交与评审证据，按时间顺序拆成 11 集独立小故事。

- **EP01 ~ EP03**：破除「AI 一句话做游戏」幻想，吃科技 / AI 编程自然流量。
- **EP04 ~ EP08**：视觉证据最狠的 5 集（黑成煤球、5 AI 抢锁、隐身 NPC、石碑折成麻花、54 秒抓包大红条），冲口碑与爆款。
- **EP09 ~ EP11**：从「驯服 AI」自然过渡到「死磕 MMO 手感与服务器」，精准筛选硬核内测玩家。

---

## EP01｜2026-10-09 ~ 10-14：头铁开坑 UE5，以为叫 AI 摆个村子就能玩，结果打包翻了 8 次车
- **当时想干嘛**：放弃早年折腾的旧路线，直接上 UE5 做原生 3D 联机 MMO，先搭新手村「灰松谷」，跑通登录、任务、打怪、存盘。
- **AI 怎么翻车 / 踩了什么坑**：第二天 Cook 差点干死机械盘，被迫先写脚本「机械盘拒绝打包」（`df176a0e1`）；AI 导建筑模型 Y 轴全反、多材质槽只贴 0 号槽；同时开 3 个渲染进程把 D3D12 显存干爆；自动跑任务的测试机器人因为村子到头目 119 米超过服务端 100 米移动上限在河边原地撞墙；第 8 次打包后 DS 启动在监听端口前空指针 `0x210` 秒崩，熬了 12.5 小时才跑通。
- **学了什么掰回来**：明白 Editor / Client / Server 三个编译目标是两码事；学会用 PDB 符号栈排查崩溃不瞎猜；先用小地块小样验通导入规则再铺整图；GPU 验证改串行。
- **手头真实证据**：提交 `937902bb7` / `df176a0e1`、`E:/vow_reign-source/docs/ashpine-valley-postmortem.md`、`E:/vow_reign-source/assets/concepts/source-prompts.md`。
- **当时没解决的新问题**：村子能进去了，但怪横着跑、放技能还能把客户端干闪退。
- **评论区抛什么问题**：「你们第一次让 AI 碰 UE5 打包时，有没有被『编辑器里好好的、一打包就报错』坑到怀疑人生？」

## EP02｜2026-10-17 ~ 10-21：野猪跳螃蟹步、火球一炸客户端就闪退
- **当时想干嘛**：把新手村占位怪换成 Tripo AI 3D 野猪，再给技能塞弹道和刀光。
- **AI 怎么翻车 / 踩了什么坑**：野猪朝向偏了，网络平滑天天跟它拧着干，满地横着跑；右键锁怪背身也能隔空挥刀；弹道特效回调里先 `ClearTimer` 销毁了自己，下一行还读变量，火球一命中客户端准时闪退；借来的学习特效包自带全屏 `ZoomBlur` 把屏幕糊成马赛克，版权也不能进包最后全删。
- **学了什么掰回来**：模型偏移同步写进网络平滑缓存；服务端加 120° 正面扇形校验和先转身再出手；定时器回调先拷局部变量再清句柄；学习素材与正式工程物理隔离。
- **手头真实证据**：提交 `f908a4d81` / `df3b23d04`、`E:/vow_reign-source/docs/source-decisions.md`（L84-L87）、`E:/vow_reign-source/docs/sword-trails-20261023.md`。
- **当时没解决的新问题**：工程暴涨到 87GB，每次打包动不动编译 2.5 小时到最后一步报错。
- **评论区抛什么问题**：「玩动作 MMO 你最忍不了哪种『廉价感』？怪横着滑步、背身砍空气，还是技能全屏光污染？」

## EP03｜2026-11-01 ~ 11-06：白编 2.5 小时 + 上线差点只换服不换库，人类给 AI 造「安检门」
- **当时想干嘛**：把职业技能线、Linux 专用服务器、后端 API 一起打包推上测试服联机。
- **AI 怎么翻车 / 踩了什么坑**：AI 爱在匿名命名空间起 `Parse`/`Fail`/`Limit` 等通用名，本机增量编译不报错，全量打包编了 **1 小时 42 分钟**炸重名；Client 又编 49 分钟炸 8 个未包 `WITH_EDITOR` 的 API；Linux Server 编 66 分钟炸 clang 缩进和 `int64`；11-06 差点只换 DS 不换 10 月旧 API/旧库，玩家一选职业全被拒收。
- **学了什么掰回来**：写 12~25 秒纯 Python 静态预检脚本（`check-ue-build-hazards.py`）提前模拟 UE Unity 分组和 Linux 规则；把打包做成 12 步流水线，硬塞 3 分钟真 MySQL + 双真客户端全栈自测。
- **手头真实证据**：`E:/vow_reign-source/docs/build-hazard-preflight-20261105.md`、`E:/vow_reign-source/scripts/check-ue-build-hazards.py`、`E:/vow_reign-source/scripts/verify-fullstack-release.py`、`E:/vow_reign-source/docs/workspace-storage-audit-20261101.md`、`E:/vowreign_assets/Local/Reviews/build-release/Release-20261107.1`。
- **当时没解决的新问题**：包稳稳打出来了，进开放世界客户端一看——人全黑成煤球。
- **评论区抛什么问题**：「用 AI 写中大型项目，是死磕提示词更有用，还是给 AI 套一堆『犯错就拦截的安检脚本』更有用？」

## EP04｜2026-11-07 ~ 11-15：照抄大厂 22 层调色翻车！编辑器美如画，客户端里人黑成剪影
- **当时想干嘛**：照抄大厂无缝大世界 MMO 的 22 层大气雾 + 后期调色拉画面质感。
- **AI 怎么翻车 / 踩了什么坑**：玩家端跑的是 `-d3d11 -sm5`（没 Lumen、没虚拟阴影），固定斜俯视角根本看不到天空，大雾反而糊成灰纱还盖住红圈预警；之前全在编辑器 D3D12/高画质下调的；主角衣服固有色贴图太黑（亮度中位数 0.01~0.06）直接成黑影；自动测亮度脚本最初还把人物自己的影子算进了地面亮度。
- **学了什么掰回来**：自建「可读性优先」俯视角画面规则——统一胶片曝光 + 通道 1 角色专光 + 高光保护不污染技能特效 + 自动三档画质/三镜距扣影测对比度工具。
- **手头真实证据**：`E:/vow_reign-source/docs/look-mechanism-20261107.md`、`E:/vow_reign-source/docs/look-figure-albedo-20261202.md`、`E:/vowreign_assets/Local/Reviews/look-capture-20261122`、`E:/vowreign_assets/Local/Reviews/look-capture-20261129`、`E:/vowreign_assets/Local/Reviews/look-content-20261202/fenfa`、`E:/vowreign_assets/Local/Reviews/map03-n15-r63-live-20261102.mp4`。
- **当时没解决的新问题**：画面找到门道后开始飘，两台电脑开五六个 AI 并行施工，直接打成「AI 内战」。
- **评论区抛什么问题**：「玩俯视角端游，你更要电影感拉满，还是哪怕开最低画质也能一眼看清红圈预警和自己人在哪？」

## EP05｜2026-11-12 ~ 11-16：一天狂交 396 个 Commit 的代价——5 个 AI 抢编译锁，把同伙饿了 3 小时
- **当时想干嘛**：两台电脑 + 多工作树 + 多 AI 并行赶十张图和九职业。
- **AI 怎么翻车 / 踩了什么坑**：11-12 晚五条 AI 线抢一把编译锁：没排队导致一条线饿了 3 小时；非原子锁导致同秒双开 UBT 撑爆内存；UE 5.9 的 UBT 藏在 `dotnet` 里旧脚本认不出来；还有 AI 占着编译锁跑界面走查不撒手。11-13 单日狂交 396 次提交，进度板涨成 849KB。
- **学了什么掰回来**：一台机器只留一个总控、合完即删临时工作树；用系统硬链接写原子排队编译锁（`build-lock.py`），自动识破死锁和 `dotnet` 偷跑编译。
- **手头真实证据**：`E:/vow_reign-source/docs/build-lock-20261113.md`、`E:/vow_reign-source/scripts/ue/build-lock.py`、`E:/vow_reign-source/docs/ch1-fix-board.md`、`E:/vow_reign-source/skills/vowreign-long-task-orchestration/SKILL.md`。
- **当时没解决的新问题**：多 AI 不打架了，19.1 测试包上线一看——雪原 NPC、囚牢门、弩箭全隐身了。
- **评论区抛什么问题**：「试过同时开 5 个 AI 改同一个工程吗？最后到底是效率起飞，还是互相抢内存、擦屁股？」

## EP06｜2026-11-18 ~ 11-21：「隐身 NPC 灵异事件」+ AI 自画草稿 UI 被当场毙掉
- **当时想干嘛**：把新图内容发进 19.1 测试包，顺手让 AI 重做粗糙的仓库/背包/Esc 菜单。
- **AI 怎么翻车 / 踩了什么坑**：AI 用字符串路径 `LoadObject("/Game/...")` 动态加载资源，Cook 根本看不见，导致 6 大类资源漏包、雪原 NPC 变「空中飘名」；AI 自画的纯代码「素铁细框」UI 被当场打回，旧界面 6 个窗口写了 6 套互不兼容的格子，花纹压字、文字截断。
- **学了什么掰回来**：写 `check-cook-path-refs.py` 自动扫全仓字符串路径防漏包；UI 改成「生图工具出三套方向给人挑 → 切九宫格皮肤表 → 共享组件 + 三档分辨率 `safe-check.json` 像素级防顶框防截字」。
- **手头真实证据**：`E:/vow_reign-source/docs/cook-path-refs-20261121.md`、`E:/vowreign_assets/Local/Reviews/cook-path-refs-20261121/r19-1.json`、`E:/vow_reign-source/docs/ui-redesign-20261118.md`、`E:/vowreign_assets/SourceArt/UiIntake20261118/r3-components/_sheets`、`E:/vowreign_assets/Local/Reviews/prompt-ui-20261128/shots-r2`、`E:/vowreign_assets/Local/Reviews/levelup-glow-20261119/levelup-glow-preview.gif`。
- **当时没解决的新问题**：界面体面了、模型不隐身了，拉近一看主角和 Boss——AI 3D 建模恐怖谷来了。
- **评论区抛什么问题**：「看一款独立游戏，你最容易一眼看出『廉价感/AI味』的是建模贴图，还是字顶边框、排版乱的 UI？」

## EP07｜2026-11-16 ~ 11-26：AI 3D 建模的恐怖谷——石碑跟着脊柱折成麻花，主角换头脖子裂开
- **当时想干嘛**：用 AI 3D 流水线批量把九职业男女造型和章节 Boss（如 B03「负碑石卫」）铺进游戏。
- **AI 怎么翻车 / 踩了什么坑**：AI 自己写脚本传权重绑骨拉成车祸现场；高精度头模接身体，脖子一道大裂口且阴阳脸；Boss 背上的大石碑整块绑骨后，一弯腰石碑像橡皮泥一样折成麻花、死后平躺插进地底；特效大橙球出完伤还悬在半空。
- **学了什么掰回来**：立规矩「AI 绝不自己绑骨」；人类啃完 Blender 教程教 AI 做「重构网格取脖子带 + LAB 统一肤色」20 分钟自动换头；Boss 用 Tripo Segment 拆刚性石碑死挂 `Spine1`（0% 变形），死亡瞬间 `detach` 砸地躺平、本体跪坐倚碑，并搭零编译 UE 5.9 独立验收场。
- **手头真实证据**：`E:/vow_reign-source/skills/vowreign-head-body-fusion/SKILL.md`、`E:/vow_reign-source/skills/vowreign-boss-polish-pipeline/SKILL.md`、`E:/vowreign_assets/Local/Reviews/b03_prod_pie`、`E:/vowreign_assets/Local/Reviews/b04_formal_map08_pie_20261123`、`E:/vowreign_assets/Local/Reviews/hero-dunwei-integration-20261126/shots/inspect`、`E:/vowreign_assets/SourceArt/CharacterIntake20261124/Professions/_login-ref`。
- **当时没解决的新问题**：人物和 Boss 能见人了，进测试服挂机几小时——游戏越打越卡变成 PPT。
- **评论区抛什么问题**：「如果独立 MMO 用 AI 生成 3D 粗模、人类再拆件修权重修接缝，你能接受吗？看 Boss 战你最出戏的是穿模、动作僵还是死亡原地消失？」

## EP08｜2026-11-29：「跑步 60 帧、一打怪变 PPT」——真凶竟是每 0.5 秒写盘的伤害统计
- **当时想干嘛**：测试服挂机几小时变卡，原本怀疑数据库缺索引。
- **AI 怎么翻车 / 踩了什么坑**：加索引照样卡、重登也卡；录追踪还踩了引擎中文路径截断冷坑；好不容易录出 83 秒 `lag.utrace`，发现 **54 秒** 全堵在伤害统计 `ClientDamageBatch`——AI 每 0.5 秒就在主线程把 0.65MB、1681 行只增不减的历史 JSON 序列化 + 写盘 + 备份覆盖，平均每次出伤硬卡 **561 毫秒**！
- **学了什么掰回来**：记住「性能先抓 Profiler 绝不瞎猜」；参考魔兽 Details 改成 10 秒自动切场、同名怪合并、历史点开才读、打怪绝不写盘，主档压到 **412 字节**（载入 3ms）。
- **手头真实证据**：`E:/vow_reign-source/docs/dps-meter-lag-20261129.md`、`E:/vowreign_assets/Local/Reviews/lag-trace-20261129`。
- **当时没解决的新问题**：客户端丝滑了，测试服还是隐隐一顿一顿——锅在服务器自己身上。
- **评论区抛什么问题**：「你见过最哭笑不得的性能 Bug 是啥？来比比『每 0.5 秒主线程重写全量历史 JSON』有多离谱。」

## EP09｜2026-12-02 ~ 12-06：1 个人上线就把服务器干到 10 帧！恶补 200 人同服的网络课
- **当时想干嘛**：单台服务器稳撑 200~500 人、走位丝滑又能防变速/瞬移外挂。
- **AI 怎么翻车 / 踩了什么坑**：开放世界 1 个人在线、180 只醒怪，DS 就被干到 **10~13 帧**；`perf` 抓出一堆离谱浪费：怪 100Hz 默认同步、发呆怪每帧扫地面、护送 NPC 遍历全场、控制器每帧读命令行、无头 Linux 还在跑骨骼；修完后又每 61 秒卡 185~435ms，发现引擎把 DS 的 GC 锁死了单线程；切客户端快路径减负后，又暴露出变速齿轮和断网攒包漏洞。
- **学了什么掰回来**：静止怪停 Tick/降频、加 `-useperfthreads` 解锁多线程 GC（435ms → 69ms）；落地防外挂/手感/带宽三层平衡——服务端真实挂钟时间桶 + UE 时间差检测、56m/64m 滞回 AOI（视野面积砍 86%）、远端自适应抗抖插值。
- **手头真实证据**：`E:/vow_reign-source/docs/ds-client-offload-20261202.md`、`E:/vow_reign-source/docs/movement-sync-balance-20261206.md`、`E:/vow_reign-source/game/Vowreign/Source/Vowreign/Character/VowCharacterMovementComponent.ClientAuthority.cpp`。
- **当时没解决的新问题**：服务器撑住了，真人进服验细节，AI「嘴上说修好了、实机还坏着」开始频繁坑人。
- **评论区抛什么问题**：「玩多人网游你更烦哪种？为了死防外挂偶尔被服务器强行拉回，还是允许极小容差换丝滑走位？」

## EP10｜2026-12-02 ~ 12-07：AI 嘴上说「修好了」，实机 Boss 还在背身戳空气 + 忘合分支连漏两包
- **当时想干嘛**：冲刺磨交互手感（补 31 套音效动效）、修 Boss 朝向和聊天悬停，合包发测试服。
- **AI 怎么翻车 / 踩了什么坑**：AI 修霜旗 Boss 侧身只把刀光转了 -90°，骨骼本身偏了 101° 照样背身打人；转正胸口后被人类追着做实机截图，又抓出长枪拖在屁股后戳空气；聊天悬停不弹，是因为社交 HUD 每秒销毁重建整个聊天列表；同时 12-06 改完的自动攻击分支躺本地忘合，连漏两个正式包。
- **学了什么掰回来**：贯彻「无图无真相」（无界面脚本量骨骼 + 枪尖点积 > 0.98 + 实机截屏）；聊天列表按指纹键按需刷新；立全仓最高红线 `release-queue.md` + `check-release-queue.py` 发包前核对提交号。
- **手头真实证据**：`E:/vow_reign-source/docs/playtest-fixes-20261206.md`、`E:/vow_reign-source/docs/game-feel-20261202.md`、`E:/vowreign_assets/Local/Reviews/ui-v5-hud-20261204`、`E:/vowreign_assets/Local/Reviews/game-feel-20261202/gallery`、`E:/vow_reign-source/docs/release-queue.md`。
- **当时没解决的新问题**：PC + 78.8MB 安卓单包 APK + 双端热更都上线了，但真打起来「能跑」离「上头」还差一截。
- **评论区抛什么问题**：「用 AI 写代码，最让你血压飙升的一句话是不是『我已经彻底修复了』？你们怎么逼 AI 交真证据？」

## EP11｜2026-12-07 ~ 12-08（现状）：框架终于全跑通，但 11 条「挑刺清单」说明——好玩只能靠真人磨
- **当时想干嘛**：大框架齐活（`20261208.1` 线上在跑），自己当毒舌玩家下场磨手感。
- **当前真实短板**：一天憋出 11 条真实不爽——自动寻路开背包就停步、窗口不能堆叠多开、远弓击退被怪挡住、技能没绿色射程预览且米/码混用、所有 Boss 技能空档不会平 A、伤害系数与长 CD 节奏不够爽；表 2 里还悬着一条 12-03 的旧手感分支待拍板。
- **学了什么掰回来**：想通了一件事——AI 能 60 天帮你搭起庞大工程骨架，但「按着爽不爽」AI 替你感受不了。修完这 11 条后，必须把真玩家拉进来一起测、一起骂、一起改。
- **手头真实证据**：`E:/vow_reign-source/docs/combat-ux-tuning-20261207.md`、`E:/vow_reign-source/docs/release-queue.md`、`E:/vow_reign-source/docs/design/weapon-oath-forge-20261207/v5-real-ui.html`、`E:/vowreign_assets/Local/Reviews/mobile-client-20261203`。
- **当前没解决的新问题（接抖音内测招募）**：九职业实战平衡、多人混战压测、双端手感打磨、副本开荒难度。
- **评论区抛什么问题**：「《代号：VOW》现在 PC 和安卓都能跑了，但手感还在每天挨骂每天改。如果拉你当第一批毒舌内测官，你最想先拿哪个职业下场挑刺——扛盾贴脸、拉弓风筝，还是带元素宝宝？评论区报职业，挑最会找茬的老哥先发测试包！」
