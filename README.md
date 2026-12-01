# 《9-nine-》全系列 6 部 · REDMI Watch 5 移植合集 (`9-nine-rw5`)

将调色板（Palette）旗下视觉小说《9-nine-》**正篇 4 部曲 + 新章《9-nine- NewEpisode》 + 外传《as:9-nine- ARTEISIA》** 全系列 6 部作品以统一架构移植至 **REDMI Watch 5**（小米 Vela QuickApp，屏幕分辨率 `432×514`，`128 MB RAM`），全系列均提供可**同时安装共存**的双版本构建：

- **标准版（`< 10 MB`）**：完整保留高音质标题 BGM 与 OP/ED 视频动画（5.12 分钟 NewEpisode 完整 ED 动画 / Ep1–4 与 ARTEISIA OP 动画），单包体积 `< 10,000,000 B`。
- **轻量版（`< 4 MB`，`v0.1.0`）**：严格控制在 **`< 4,000,000 B`** 以内，去除音乐与 OP/ED 动画、完整保留全剧本/立绘/CG/存档与 UI；**全部标题主视觉以 `432×514` 4:4:4 高画质从无损原图直压**，采用独立包名（`*_lite.rw5`）与存储前缀，可与标准版**同时下载安装**且互不冲突。

---

## 标题界面实机截图（Xiaomi Vela Watch 5 模拟器实拍）

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep1-kokoiro-title.png" width="320" alt="Ep1 九次九日九重色 标题界面" /><br />
      <strong>Episode 1 · 《9-nine- 九次九日九重色》</strong><br />
      女主：九条都 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/kokoiro-v0.1.2">标准版</a> · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0">轻量版 (&lt;4MB)</a>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep2-sorairo-title.png" width="320" alt="Ep2 天色天歌天籁音 标题界面" /><br />
      <strong>Episode 2 · 《9-nine- 天色天歌天籁音》</strong><br />
      女主：新海天 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/sorairo-v0.1.2">标准版</a> · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0">轻量版 (&lt;4MB)</a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep3-haruiro-title.png" width="320" alt="Ep3 春色春恋春熙风 标题界面" /><br />
      <strong>Episode 3 · 《9-nine- 春色春恋春熙风》</strong><br />
      女主：香坂春风 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/haruiro-v0.1.2">标准版</a> · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0">轻量版 (&lt;4MB)</a>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep4-yukiiro-title.png" width="320" alt="Ep4 雪色雪花雪之痕 标题界面" /><br />
      <strong>Episode 4 · 《9-nine- 雪色雪花雪之痕》</strong><br />
      女主：结城希亚 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/yukiiro-v0.1.2">标准版</a> · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0">轻量版 (&lt;4MB)</a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep5-newepisode-title.png" width="320" alt="NewEpisode 9-nine- 新章 标题界面" /><br />
      <strong>NewEpisode · 《9-nine- 新章》（初始水面教室 · 含特别篇）</strong><br />
      女主：九条都 &amp; 苏菲堤雅 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/newepisode-v0.1.0">标准版 newepisode-v0.1.0</a> · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0">轻量版 lite-v0.1.0 (&lt;4MB)</a>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep6-arteisia-title.png" width="320" alt="as:9-nine- ARTEISIA 标题界面" /><br />
      <strong>as:9-nine- ARTEISIA</strong><br />
      女主：阿尔特西亚 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/arteisia-v0.1.0">标准版 arteisia-v0.1.0</a> · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0">轻量版 lite-v0.1.0 (&lt;4MB)</a>
    </td>
  </tr>
</table>

---

## 一、标准版总览（`< 10 MB` · 含标题音乐与 OP / ED 动画）

| 作品 | 工程目录 | RPK 体积 | 剧本覆盖（全简体中文） | Gallery CG | OP / ED 动画 | 字体子集 | 发布下载 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Episode 1**<br>《9-nine- 九次九日九重色》 | [`nine-kokoiro-rw5/`](nine-kokoiro-rw5/) | `9,920,737 B`<br>(`9.46 MiB`) | 17 剧本 / 17 章<br>74 节点 / 8,049 句 | 22 组<br>73 张 | OP 384×216 q70<br>6 fps (599 帧) | 2,172 字形<br>(`0` 缺字) | [Releases `kokoiro-v0.1.2`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/kokoiro-v0.1.2) |
| **Episode 2**<br>《9-nine- 天色天歌天籁音》 | [`nine-sorairo-rw5/`](nine-sorairo-rw5/) | `9,862,033 B`<br>(`9.41 MiB`) | 36 剧本 / 21 章<br>56 节点 / 10,385 句 | 22 组<br>72 张 | OP 384×216 q51<br>5 fps (623 帧) | 2,246 字形<br>(`0` 缺字) | [Releases `sorairo-v0.1.2`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/sorairo-v0.1.2) |
| **Episode 3**<br>《9-nine- 春色春恋春熙风》 | [`nine-haruiro-rw5/`](nine-haruiro-rw5/) | `9,876,049 B`<br>(`9.42 MiB`) | 48 剧本 / 15 章<br>78 节点 / 10,659 句 | 18 组<br>100 张 | OP 384×216 q51<br>5 fps (493 帧) | 2,426 字形<br>(`0` 缺字) | [Releases `haruiro-v0.1.2`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/haruiro-v0.1.2) |
| **Episode 4**<br>《9-nine- 雪色雪花雪之痕》 | [`nine-yukiiro-rw5/`](nine-yukiiro-rw5/) | `9,849,489 B`<br>(`9.39 MiB`) | 52 剧本 / 23 章<br>212 节点 / 12,665 句 | 19 组<br>108 张 | OP 320×180 q50<br>5 fps (551 帧) | 2,461 字形<br>(`0` 缺字) | [Releases `yukiiro-v0.1.2`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/yukiiro-v0.1.2) |
| **NewEpisode**<br>《9-nine- 新章》 | [`nine-newepisode-rw5/`](nine-newepisode-rw5/) | `9,874,785 B`<br>(`9.42 MiB`) | 23 剧本 / 19 章<br>99 节点 / 4,125 句 | 10 组<br>79 张 | ED 288×162 q55<br>2 fps (624 帧, 5m12s) | 1,913 字形<br>(`0` 缺字) | [Releases `newepisode-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/newepisode-v0.1.0) |
| **ARTEISIA**<br>《as:9-nine- ARTEISIA》 | [`nine-arteisia-rw5/`](nine-arteisia-rw5/) | `9,877,473 B`<br>(`9.42 MiB`) | 48 剧本 / 28 章<br>51 节点 / 11,401 句 | 24 组<br>148 张 | OP 304×171 q52<br>3 fps (299 帧, 99.6s) | 2,774 字形<br>(`0` 缺字) | [Releases `arteisia-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/arteisia-v0.1.0) |

---

## 二、轻量版总览（`< 4 MB` · `lite-v0.1.0` · 去音乐与 OP/ED · 无损源高清标题画质）

全部 6 款轻量版均由官方无损原图直接重编码，**去除 `.opus` 音频、`system.audio` 及 OP/ED 视频动画（遇到剧情动画节点自动无缝跳过）**，其余全剧本、立绘、CG 鉴赏、30 存档槽、章节目录与 UI 逻辑与标准版完全一致：

| 作品 | 工程目录 | 包名（与标准版可共存） | RPK 体积 (`< 4 MB`) | 标题 CG 规格（4:4:4） | 剧情 CG / 背景规格 | 立绘 / 表情 PNG | 统一发布 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Ep1 九次九日九重色 轻量版** | [`nine-kokoiro-rw5-lite/`](nine-kokoiro-rw5-lite/) | `com.antigravity.nine_kokoiro_lite.rw5` | `3,972,289 B` (`3.79 MiB`) | `432×514` q=94/92/92 | EV `432×243` q=67<br>BG `344×194` q=60 | 256 色 PNG (43 份) | [`lite-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0) |
| **Ep2 天色天歌天籁音 轻量版** | [`nine-sorairo-rw5-lite/`](nine-sorairo-rw5-lite/) | `com.antigravity.nine_sorairo_lite.rw5` | `3,972,305 B` (`3.79 MiB`) | `432×514` q=94/92/92 | EV `400×225` q=67<br>BG `320×180` q=61 | 256 色 PNG (66 份) | [`lite-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0) |
| **Ep3 春色春恋春熙风 轻量版** | [`nine-haruiro-rw5-lite/`](nine-haruiro-rw5-lite/) | `com.antigravity.nine_haruiro_lite.rw5` | `3,961,585 B` (`3.78 MiB`) | `432×514` q=92/88/88 | EV `352×198` q=58<br>BG `296×166` q=53 | 256 色 PNG (63 份) | [`lite-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0) |
| **Ep4 雪色雪花雪之痕 轻量版** | [`nine-yukiiro-rw5-lite/`](nine-yukiiro-rw5-lite/) | `com.antigravity.nine_yukiiro_lite.rw5` | `3,976,353 B` (`3.79 MiB`) | `432×514` q=90/86/86 | EV `304×171` q=53<br>BG `256×144` q=44 | 160 色 PNG (77 份) | [`lite-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0) |
| **NewEpisode 新章 轻量版** | [`nine-newepisode-rw5-lite/`](nine-newepisode-rw5-lite/) | `com.antigravity.nine_newepisode_lite.rw5` | `3,935,121 B` (`3.75 MiB`) | 7 张全 `432×514` q=92/88 | 117 张 CG/BG 全保持 `400×225` q=64 | 256 色 PNG (63 份) | [`lite-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0) |
| **as:9-nine- ARTEISIA 轻量版** | [`nine-arteisia-rw5-lite/`](nine-arteisia-rw5-lite/) | `com.antigravity.nine_arteisia_lite.rw5` | `3,988,257 B` (`3.80 MiB`) | `432×514` q=92 (4:4:4) | 271 张 CG/BG 全保持 `256×144` q=50 | 80/96 色 PNG (69 立绘 + 51 图集) | [`lite-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0) |

---

## 共同设计规格与专项优化

- **纯非 R18 中文主线（`XRated=false`）与零语音**：严格剔除原版 `adult.xp3*` 与 `voice.xp3`，包内零 R18 资源与零语音开关；对齐 KiriKiri `!checkAdult()` / `sf.age_version==0` 剧情与多条件分支（完整支持 Ep4 `D02`/`D20` 与 NewEpisode `e02`/`e04c`/`e06b`/`e08` 计数与进度）。
- **标准版与轻量版双包共存架构**：标准版（`com.antigravity.nine_*.rw5`）与轻量版（`com.antigravity.nine_*_lite.rw5`）使用各自独立的包名、存储键值前缀（`*_rw5_*` / `*_lite_rw5_*`）与 VVD 环境，**同一台手表上可同时下载安装全部 12 款应用**，存档互不覆盖。
- **9-nine- 原作 UI 与标题主视觉解锁**：
  - 保留原作竖排 Logo 与右下角 5 枚斜切按钮（`New Game`、`Load Game`、`Config`、`Gallery`、`End Game`）；
  - Ep1–4 严格按原作进度解锁 3 张主视觉；**NewEpisode 严格对齐 `main/default.tjs` 还原全部 7 张主视觉**：初始为空无人物的水面教室（`title_bg2.png`），通关终章 `e07` 解锁并自动切换白底落樱（`title_bg9.png`），通关特别篇 `e08` 后解锁全 7 张（含九条都、苏菲堤雅、结城希亚等主视觉）。
- **NewEpisode 原作对齐与专项修复**：
  - 修复 `e03b`/`e06a` 中 `sd_z01`/`sd_z02` 底座与人物脸部层混排导致背景变黑的问题；轻量版将 71 组高频小嘴型差分映射至 18 张画廊完整版以同时兼顾画质与 `< 4 MB` 体积；
  - 还原 `e01a` 开篇 `red + efxbg_horror` 暗红烟雾氛围底图、替换 `e07` 末尾 `$f.name;` 为 `Nine`，优化 `都Ａ`/`春風Ａ` 表情回退（注：Steam 版 `fgimage.xp3` 缺失 3 个春风 `Ｙシャツ` 全年龄 TLG 图层，已安全回退至 `私服`）。
- **`as:9-nine- ARTEISIA` 解包与专项适配**：
  - 实现 `CxEncryption` 与纯 Python `TJS/4s0` PBD 解密解包，提取全部 28 章中文剧本（`48` 脚本 / `11,401` 句对白）、`24 组 / 148 张` Gallery CG 与全套 1080p 缩放立绘（半身裁剪至 `810px`、`243px` 高度渲染，自动过滤同名杂兵叠加并限制单帧最多 3 立绘）；
  - 保留第 12 章（`extra_12_2.txt`）剧内 OP 动画及 Gallery OP 鉴赏入口（`304×171 q=52 @ 3 fps`，`299` 帧，为控制在 `10 MB` 内略去第 27 章片尾 `ed` 视频），轻量版遇到 `movie` 节点支持前后向（`上一句`/`下一句`）无缝跳过。
- **统一音乐与响度匹配（仅标准版）**：仅保留 `36 kbps` Opus `title-bgm.opus`（`-11.03 LUFS` / ARTEISIA `-8.56 LUFS`）与经 EBU R128 响度对齐的 `opening-bgm.opus`（`-10.45` ~ `-10.51 LUFS`）；**仅在标题 hub、直达标题二级界面及 OP/ED 动画播放音乐**，游戏正文与局内菜单全程静音。
- **字体、排版与防立绘叠影**：`SourceHanSansSC-Regular.otf` / `NotoSansCJKsc-Regular.otf` 子集化（预烘焙 `locl ZHS`，`globalSubrs=0`，全系列 `0` 缺字）；内置中文禁则断行、`filter_duplicate_chars` 剔除同角遮罩特写/局部特写/同位过渡叠影。

---

## 目录结构

```text
9-nine-rw5/
├── docs/screenshots/              # 6 款标准版实机标题界面截图（Xiaomi Vela Watch 5 模拟器实拍）
├── nine-kokoiro-rw5/              # Ep1 标准版（源码 src/、测试 tests/、工具 tools/、元数据 converted/、报告 reports/）
├── nine-sorairo-rw5/              # Ep2 标准版
├── nine-haruiro-rw5/              # Ep3 标准版
├── nine-yukiiro-rw5/              # Ep4 标准版
├── nine-newepisode-rw5/           # NewEpisode 新章标准版
├── nine-arteisia-rw5/             # as:9-nine- ARTEISIA 标准版
├── nine-kokoiro-rw5-lite/         # Ep1 轻量版 (<4MB)
├── nine-sorairo-rw5-lite/         # Ep2 轻量版 (<4MB)
├── nine-haruiro-rw5-lite/         # Ep3 轻量版 (<4MB)
├── nine-yukiiro-rw5-lite/         # Ep4 轻量版 (<4MB)
├── nine-newepisode-rw5-lite/      # NewEpisode 新章轻量版 (<4MB)
├── nine-arteisia-rw5-lite/        # as:9-nine- ARTEISIA 轻量版 (<4MB)
├── .gitignore
└── README.md
```

---

## 本地测试、构建与验包复现

> 工具链要求：`Node.js`、`Python 3`（含 `Pillow`、`fontTools`）与固定 **`aiot-toolkit 1.1.0`**（切勿升级，已内嵌 PNG/JPEG 无损直通、Store/Deflate 混合打包与 r1 重签名）。

进入对应作品目录（以 `nine-newepisode-rw5` 或 `nine-newepisode-rw5-lite` 为例）：

```powershell
cd nine-newepisode-rw5

# 1. 运行剧情引擎与 UI 自动化测试
node --test tests/engine.test.cjs tests/ui.test.cjs

# 2. 使用 aiot-toolkit 1.1.0 编译并重签名生成 .rpk / .bin 至 dist/
node tools/build.cjs

# 3. 独立二次验包审计（ZIP CRC、内外层签名、全文件摘要、图像解码、全字库覆盖、零 R18/语音）
python tools/audit_package.py
```

---

## 全系列 12 款产物验证记录

| 作品与版本 | 包名 | 自动化单测 | 二次验包审计 | Vela Watch 5 模拟器实测 | RPK SHA-256 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Ep1 标准版 `v0.1.2` | `com.antigravity.nine_kokoiro.rw5` | `15/15 PASS` | `PASS` | `PASS` (`0` 错误) | `ea18d177fd86440230ece67a55581024e9a2761ac9358a31cb5a323f281ac380` |
| Ep2 标准版 `v0.1.2` | `com.antigravity.nine_sorairo.rw5` | `13/13 PASS` | `PASS` | `PASS` (`0` 错误) | `f995f33c84f99c411b010879562eab93a80c1d8cdb2ccc52dce58e8a87a0ab2e` |
| Ep3 标准版 `v0.1.2` | `com.antigravity.nine_haruiro.rw5` | `13/13 PASS` | `PASS` | `PASS` (`0` 错误) | `4b2cd1a50c515cf556654c51379b0a3537805a5f5facd3676ed0cd0f3ac6e11a` |
| Ep4 标准版 `v0.1.2` | `com.antigravity.nine_yukiiro.rw5` | `13/13 PASS` | `PASS` | `PASS` (`0` 错误) | `1ee44bdde7768f26613aca26a19a72adca6ead44b529814e897acc48a184ff8b` |
| **NewEpisode 标准版 `v0.1.0`** | `com.antigravity.nine_newepisode.rw5` | `13/13 PASS` | `PASS` | `PASS` (峰值 `9.54 MiB`) | `9cc43e0ba31677efd45d03a13a59642cf4461230a666f34a93f1a8a57fab3562` |
| **ARTEISIA 标准版 `v0.1.0`** | `com.antigravity.nine_arteisia.rw5` | `13/13 PASS` | `PASS` | `PASS` (峰值 `10.19 MiB`) | `e5df7310aaeac529ad47d6823a41c1adee0e11da0ef5aae6864b01a346d4b3b0` |
| **Ep1 轻量版 `v0.1.0`** | `com.antigravity.nine_kokoiro_lite.rw5` | `14/14 PASS` | `PASS` | `PASS` (峰值 `10.88 MiB`) | `a841950dd67ed185926791794c1d2e3ecd342fbdd9c7022b4b7c269d7c5b5600` |
| **Ep2 轻量版 `v0.1.0`** | `com.antigravity.nine_sorairo_lite.rw5` | `13/13 PASS` | `PASS` | `PASS` (峰值 `8.22 MiB`) | `82343346968e868577273f565edaaf8ef208ffe26889155ffc618d1c3db72503` |
| **Ep3 轻量版 `v0.1.0`** | `com.antigravity.nine_haruiro_lite.rw5` | `13/13 PASS` | `PASS` | `PASS` (峰值 `8.56 MiB`) | `42a042c76a616d9b369bf87da99dbe0996aab58247f922664ad9b230c5b2e793` |
| **Ep4 轻量版 `v0.1.0`** | `com.antigravity.nine_yukiiro_lite.rw5` | `13/13 PASS` | `PASS` | `PASS` (峰值 `8.27 MiB`) | `c42e221970511b136a1e9b6bfab461fc298dcca378b2d4bb543ac45fb06d3d0c` |
| **NewEpisode 轻量版 `v0.1.0`** | `com.antigravity.nine_newepisode_lite.rw5` | `13/13 PASS` | `PASS` | `PASS` (峰值 `9.10 MiB`) | `ea97ba9e4cff43723d43f373aaed902ba3a0635d75c934a834590f40f176c0ea` |
| **ARTEISIA 轻量版 `v0.1.0`** | `com.antigravity.nine_arteisia_lite.rw5` | `13/13 PASS` | `PASS` | `PASS` (峰值 `7.55 MiB`) | `925a2c5bb0beb75579fcf6621b509aae1c852f8b9676177b91505f14182e311d` |

> **验证边界说明**：全部 12 款应用均已通过源码单元测试、RPK 静态审计与官方 Xiaomi Vela Watch 5（`432×514`，`128 MB RAM`）模拟器安装、单模拟器标准版+轻量版共存实测及全链路 Walkthrough（`0` panic / `0` JS 错误 / `0` 样式错误 / `0` 缺图 / `0` 缺字）；**尚未在 REDMI Watch 5 实体手表硬件上真机实测（`physicalDeviceTested: false`）**。

---

## 手表安装与版本选择说明

- **标准版（`< 10 MB`，分部发布于各 `*-v0.1.x` Release）**：含标题音乐与 OP/ED 动画，需使用支持 `> 4 MB` 快应用包的安装工具或表盘自定义工具安装，**切勿提交到仅限 4 MB 的表盘安装通道**。
- **轻量版（`< 4 MB`，统一发布于 [`lite-v0.1.0`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/lite-v0.1.0)）**：体积全部 `< 4,000,000 B`，去除音频与动画，**同时兼容各类 4 MB 上限的安装通道**，并与标准版采用完全不同的包名与存档前缀，**两者可同时安装在同一块 REDMI Watch 5 手表上**。
