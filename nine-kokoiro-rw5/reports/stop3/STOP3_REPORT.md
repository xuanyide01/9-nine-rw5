# Stop 3 报告（总包 < 10 MB 精炼高清版 + 模拟器实测通过）：9-nine- 九次九日九重色 · REDMI Watch 5

## 1. 完成项与关键数字
- **总包严格控制在 10 MB 内并最大化画质**：
  - **成品 `.rpk` / `.bin` 大小**：**`9,920,737 B`**（`9.46 MiB`，`v0.1.2` `versionCode: 3`，严格 `< 10,000,000 B`，预算利用率 `99.21%`），**`931`** 条目（≤ `4,100`）；
  - **CG / 背景（141 张）**：升级至 **`JPEG q80`**（`3,346,172 B`），标题 3 张主视觉 `JPEG q80`；
  - **立绘与表情图集**：`34` 张身体、`9` 张 `256×256` 表情图集及 UI 切图升级为 **`256` 色高质量 PNG**（合计 `884,953 B`）；
  - **OP 影片**：升级至 **`384×216 JPEG q70 @ 6fps`**（`599` 帧、`4,035,524 B`、`99.9s`）；
  - **音频范围收敛与响度匹配**：去除菜单/鉴赏曲，仅保留 `title-bgm.opus`（`452,607 B`，`-11.03 LUFS` / `-13.6 dB`）+ OP 曲 `opening-bgm.opus`（`479,585 B`，针对 OP 弱音前奏进行压缩与两阶段 `loudnorm` + `alimiter` 后达 `-10.49 LUFS` / `-13.9 dB`，与标题曲对齐），合计 **`932,192 B`**；音乐**仅在标题界面及由标题直接进入的界面（读档/设置/Gallery/CG/章节目录）播放**，点击 New Game、读档进游戏、章节直达以及游戏内阅读菜单/局内存读档均无音乐。
- **标题 CG 解锁、立绘进退场与文本/标点专项修复**：
  - **标题 3 CG 按原作条件解锁**：初始仅解锁 BG 1 并隐藏右上角切换条；通关一周目解锁并首次自动切 BG 2（显示 `1 | 2`）；真结局解锁并首次自动切 BG 3（显示 `1 | 2 | 3`）；设置项仅在已解锁 BG 间循环；
  - **文本与标点高度修复**：改用 `SourceHanSansSC-Regular.otf`（预烘焙 `locl ZHS` 破折号等），修正标点竖直偏高；在 `story_text.py` 修复汉化补丁 `"用户"`/`"世界的文本"`/`"香阪"`/`"三级年生"` 误差、注音→拼音、全角英数与硬断行；在 `index.ux` 按 `384px` 宽度加装中文禁则换行；
  - 修复 `prepare-story.py` 误按残留 `posName="消"` 过滤 `showmode == 3` 的缺陷，恢复 **448 帧**角色再次登场立绘；对齐 `envinit.tjs` 坐标与 `(-zpos, order)` 前后层级；进入 OP 与选项前清空舞台；
  - 清除 Vela AIOT CSS 不支持的 `border-top` 简写（实测 `Unknown style` 降为 `0`）。
- **单测、二次审计与官方 Vela Watch 5 模拟器实测**：
  - `node --test`：**15/15 全部通过**（含标题解锁、统一背景音乐、全脚本无补丁误差/无全角空格/无注音断言与进退场回归）；
  - `audit_package.py`：全项 **PASS**（SHA-256 `ea18d177fd86440230ece67a55581024e9a2761ac9358a31cb5a323f281ac380`，`897` 签名文件、`797` 图像解码、`91` 分片最大 `20,478 B`、`globalSubrs = 0` 覆盖 `21,553` 字符串 0 缺字、0 个 `adult`/`voice` 文件）；
  - **官方 Xiaomi Vela Watch 5 (432×514, 128 MB RAM) 模拟器实测 PASS**：`pm install` 成功（`success 0`），运行于 `http://127.0.0.1:43200`，标题初始锁定切换、Gallery（含 CG/章节目录/OP）、正文禁则断行与基线标点、阅读菜单返回标题全程无 panic / 无 JS 错误 / 无样式错误 / 无缺图（`audioPlayingEvents: 60`）。

## 2. 产物绝对路径
- 虚拟机在线地址：`http://127.0.0.1:43200`
- 交付总目录：`E:\Antigravity\nine-kokoiro-rw5\handoff-to-deepseek\`
- 安装包：`E:\Antigravity\nine-kokoiro-rw5\handoff-to-deepseek\dist\nine-kokoiro-rw5-v0.1.2.rpk`、`E:\Antigravity\nine-kokoiro-rw5\handoff-to-deepseek\dist\nine-kokoiro-rw5-v0.1.2.bin`
- 源码压缩包与校验：`E:\Antigravity\nine-kokoiro-rw5\handoff-to-deepseek\nine-kokoiro-rw5-v0.1.2-source.zip`、`E:\Antigravity\nine-kokoiro-rw5\handoff-to-deepseek\SHA256SUMS.txt`、`E:\Antigravity\nine-kokoiro-rw5\handoff-to-deepseek\README.md`
- 审计与实测报告：`E:\Antigravity\nine-kokoiro-rw5\reports\package-audit.json`、`E:\Antigravity\nine-kokoiro-rw5\reports\emulator-qa.json`

## 3. 未完成与未验证
- **未完成**：无。
- **未验证**：REDMI Watch 5 实体手表真机安装实测（`physicalDeviceTested: false`）。
