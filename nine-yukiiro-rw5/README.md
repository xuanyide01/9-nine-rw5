# 《9-nine- 雪色雪花雪之痕》REDMI Watch 5 移植版

将视觉小说《9-nine- 雪色雪花雪之痕》（*9 -Nine-:Episode 4*）按照 `nine-kokoiro-rw5`（`v0.1.1`）同规格独立移植至 **REDMI Watch 5**（小米 Vela QuickApp，`432×514`，运行期与总包上限 `< 10,000,000 B`）。

## 基本规格
- **包名**：`com.antigravity.nine_yukiiro.rw5`
- **应用名**：`9-nine- 雪色雪花雪之痕`
- **版本**：`0.1.2`（`versionCode: 3`）
- **目标设备**：仅 REDMI Watch 5（`432×514`）
- **构建工具链**：固定 `aiot-toolkit 1.1.0`（未升级，带 PNG/JPEG 无损直通钩子与 r1 重签名）
- **实测产物**：`9,849,489 B`（`9.39 MiB`，严格 `< 10,000,000 B` / 预算利用率 `98.49%`），`1045` 条目（远低于 `4,100` 上限）

## 内容与特性
- **纯非 R18 中文主线（`XRated=false`）**：完整覆盖 `52` 个中文剧本（`100%` 汉化覆盖，排除 `17` 个 R18 场景），编译为 `212` 个活跃剧情节点、`12,665` 句正文、`70` 处选项、`2` 个里程碑结局，分装为 `143` 个分片（单块最大 `20,478 B ≤ 28 KiB`）。严格排除 `adult.xp3*` 与 `voice.xp3`，包内零 R18 / 零语音文件与开关。
- **中文补丁与排版专项修复**：
  - 统一经 `story_text.py` 清洗 PC 硬断行 `
` / 全角空格、全角英数半角化、汉化补丁误译词与注音符号转拼音，并通过 `tests/ui.test.cjs` 遍历全节点零残留断言；
  - 对话区内置日语/中文头禁则与尾禁则换行；改用 `SourceHanSansSC-Regular.otf`（预烘焙 `locl ZHS` 居中字形含全角破折号 `—`）与 `desubroutinize=True` / `hinting=False` 子集化（`globalSubrs = 0`，`2,461` 字形，`477,980 B`，覆盖全包 `36,671` 条文本 `0` 缺字）。
- **立绘进退场、画质与高清 OP**：
  - 严格对齐 `envinit.tjs` 坐标与 `(-zpos, order)` 前后层级；修复角色再登场残留 `posName="消"`；`256` 色高质量 PNG 立绘/表情图集与 `JPEG` 高画质 CG；
  - OP 影片（`video.xp3#8`）：`320×180 JPEG q50 @ 5 fps`（`551` 帧、`2,872,342 B`、`110.18s`）。
- **9-nine- 原作 UI 与 3 CG 解锁机制**：
  - 标题界面保留竖排 Logo 与右下角 5 枚斜切按钮（`New Game`、`Load Game`、`Config`、`Gallery`、`End Game`）；按原作进度（`loop_na` / `cf_na`）逐步解锁主视觉 1/2/3 与右上角切换条；
  - **Gallery 鉴赏模式**统一收纳 **CG 鉴赏**（`19` 组 / `108` 张差分）、**章节目录**（`23` 章）与 **OP MOVIE**；阅读菜单静音且支持 30 槽存读档（含覆盖确认）、上一句回退、安全跳章与 24/28 字号切换。
- **统一音频与响度匹配**：仅保留 2 轨 `36 kbps` Opus：`title-bgm.opus`（`452,607 B`，`-11.03 LUFS`）与经两阶段 EBU R128 响度匹配后的 `opening-bgm.opus`（`493,278 B`，`-10.48 LUFS`），合计 `945,885 B`。音乐仅在标题界面及标题直达二级界面播放，进入游戏后与阅读菜单/局内存读档保持静音。

## 复现命令（在工程根目录 `E:\Antigravity\nine-yukiiro-rw5` 执行）
```powershell
node --test tests/engine.test.cjs tests/ui.test.cjs
node tools/build.cjs
python tools/audit_package.py
python tools/package_handoff.py
```

## 验证边界说明
- 已验证：`verify_stop1.py`（`PASS`）、`node --test` 13/13 全部通过、`audit_package.py` 二次验包审计（`PASS`，`0` 缺字、`0` R18/语音）、**官方 Xiaomi Vela Watch 5 (432×514, 128 MB RAM) 模拟器安装与全链路实测（`PASS`，运行于 `http://127.0.0.1:43203`，零 panic / 零 JS 错误 / 零样式错误 / 零缺图）**。
- **未验证**：REDMI Watch 5 实体手表真机安装实测（`physicalDeviceTested: false`）。
