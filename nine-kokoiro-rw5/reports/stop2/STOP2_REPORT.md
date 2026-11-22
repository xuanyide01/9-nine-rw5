# Stop 2 报告：阅读器实现与自动化测试（9-nine- 九次九日九重色 · REDMI Watch 5）

## 1. 完成项与关键数字
- **阅读器核心模块**：
  - `src/common/engine.js`：74 节点有向剧情图引擎，完整支持一周目（`loop_my=0` 宿命轮回终点 `loop1`）→ 二周目（`loop_my=1` 解锁 4 处关键选项，累计 `likable_my == 4` 进真结局 `true`，`< 4` 进轮回终点）、安全跳过章节（保留已选标记并在 OP 处停靠）、历史回退撤销选项标记、存档迁移。
  - `src/common/chunk-codec.js`：紧凑分块解码与**共享 art 引用复用**，降低 10 MB 内存环境下的 GC 与 DOM diff。
  - `src/common/auto-reader.js`：自动播放（快/中/慢三档）状态机，打字完成后按句长自动推进。
  - `src/common/opening.js`：OP 599 帧（`384×216 JPEG q70 @ 6fps`，`99.9s`）单帧直驱播放器，同步 `opening-bgm.opus`。
  - `src/common/title-music.js`：标题与全部菜单/目录/鉴赏/设置统一播放标题曲（`title-bgm.opus`），OP 播放 `opening-bgm.opus`，正文静音，带静音开关与防重入恢复。
  - `src/pages/index/index.ux` & `src/manifest.json`：按 9-nine- 原作钴蓝/青光视觉体系重建全套 `432×514` 界面（无任何语音/R18 开关），包含：标题 3 张主视觉 CG 随剧情解锁（初始隐藏切换栏仅显示 BG 1、通关一周目解锁并自动切 BG 2、二周目真结局解锁并自动切 BG 3 并持久化）、原作竖排 Logo 与斜切菜单按钮、顶贴 `432×243` 舞台+多人立绘+表情图集、钴蓝对话框+禁则换行+原作 `nameplate.png` 铭牌+`clickglyph.png`、原作六角 `select-normal.png` 选项条、30 槽存档/读档（含覆盖确认）、Gallery 内置 17 章目录 + 22 组 / 73 差分 CG 鉴赏 + OP、10 MB 内存保护（`if` 严格卸载 + 返回标题主动释放画廊/存档/舞台缓存）。
- **字体重建与复核**：切换为 `SourceHanSansSC-Regular.otf`（预烘焙 `locl ZHS` 居中破折号等），修正标点基线高度；`2,172` 字形、`417,516 B`、`globalSubrs = 0`、`missingChars = []`。
- **自动化测试**：`tests/engine.test.cjs` + `tests/ui.test.cjs` 共 **15/15 全部通过**（`120 ms`）。
- **原作 vs Watch 5 三组 1:1 视觉对照图**：生成并目检确认圆角安全边距、简体基线标点、禁则换行与表情拼合无误。
- **预算更新**：预计总包 `9,945,559 B`（`918` 条目），低于 `10,000,000 B` / `4,100` 条目上限。

## 2. 产物绝对路径
- 阅读器源码：`E:\Antigravity\nine-kokoiro-rw5\src\pages\index\index.ux`、`E:\Antigravity\nine-kokoiro-rw5\src\common\engine.js`、`E:\Antigravity\nine-kokoiro-rw5\src\common\chunk-codec.js`、`E:\Antigravity\nine-kokoiro-rw5\src\common\auto-reader.js`、`E:\Antigravity\nine-kokoiro-rw5\src\common\opening.js`、`E:\Antigravity\nine-kokoiro-rw5\src\common\title-music.js`、`E:\Antigravity\nine-kokoiro-rw5\src\manifest.json`
- 测试套件：`E:\Antigravity\nine-kokoiro-rw5\tests\engine.test.cjs`、`E:\Antigravity\nine-kokoiro-rw5\tests\ui.test.cjs`
- 视觉对照图：`E:\Antigravity\nine-kokoiro-rw5\reports\stop2\comparison_1_title.png`、`E:\Antigravity\nine-kokoiro-rw5\reports\stop2\comparison_2_dialogue_portrait.png`、`E:\Antigravity\nine-kokoiro-rw5\reports\stop2\comparison_3_choices.png`

## 3. 未完成与未验证
- **未完成**：Stop 3（`aiot-toolkit 1.1.0` 构建 `.rpk`/`.bin`、二次验包审计、`README.md` 与 `handoff-to-deepseek/` 交付目录整理），待 Stop 2 验收通过后开始。
- **未验证**：Vela 模拟器与 REDMI Watch 5 真机安装实测（按任务边界交由验收方执行，未运行）。
