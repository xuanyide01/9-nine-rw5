# 《9-nine-》全系列 4 部 · REDMI Watch 5 移植合集 (`9-nine-rw5`)

将调色板（Palette）旗下视觉小说《9-nine-》正篇 4 部曲全员以统一规格独立移植至 **REDMI Watch 5**（小米 Vela QuickApp，屏幕分辨率 `432×514`），**每部成品 `.rpk` 安装包与运行期资源均严格控制在 `10 MB`（`< 10,000,000 B`）以内**，当前统一版本 **`v0.1.2`**（`versionCode: 3`）。

---

## 标题界面实机截图（Xiaomi Vela Watch 5 模拟器 1:1 实拍）

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep1-kokoiro-title.png" width="320" alt="Ep1 九次九日九重色 标题界面" /><br />
      <strong>Episode 1 · 《9-nine- 九次九日九重色》</strong><br />
      女主：九條都 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/kokoiro-v0.1.2">下载 kokoiro-v0.1.2</a>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep2-sorairo-title.png" width="320" alt="Ep2 天色天歌天籁音 标题界面" /><br />
      <strong>Episode 2 · 《9-nine- 天色天歌天籁音》</strong><br />
      女主：新海天 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/sorairo-v0.1.2">下载 sorairo-v0.1.2</a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep3-haruiro-title.png" width="320" alt="Ep3 春色春恋春熙风 标题界面" /><br />
      <strong>Episode 3 · 《9-nine- 春色春恋春熙风》</strong><br />
      女主：香坂春风 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/haruiro-v0.1.2">下载 haruiro-v0.1.2</a>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/ep4-yukiiro-title.png" width="320" alt="Ep4 雪色雪花雪之痕 标题界面" /><br />
      <strong>Episode 4 · 《9-nine- 雪色雪花雪之痕》</strong><br />
      女主：结城希亚 · <a href="https://github.com/xuanyide01/9-nine-rw5/releases/tag/yukiiro-v0.1.2">下载 yukiiro-v0.1.2</a>
    </td>
  </tr>
</table>

---

## 4 部作品规格与 Releases 下载总览（`v0.1.2`）

| 作品 | 工程目录 | RPK 体积 (`< 10 MB`) | 剧本覆盖（全简体中文） | Gallery CG | OP MOVIE | 字体子集 | 发布下载 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Episode 1**<br>《9-nine- 九次九日九重色》 | [`nine-kokoiro-rw5/`](nine-kokoiro-rw5/) | `9,920,737 B`<br>(`9.46 MiB`) | 17 剧本 / 17 章<br>74 节点 / 8,049 句 | 22 组<br>73 张 | 384×216 q70<br>6 fps (599 帧) | 2,172 字形<br>(`0` 缺字) | [Releases `kokoiro-v0.1.2`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/kokoiro-v0.1.2) |
| **Episode 2**<br>《9-nine- 天色天歌天籁音》 | [`nine-sorairo-rw5/`](nine-sorairo-rw5/) | `9,862,033 B`<br>(`9.41 MiB`) | 36 剧本 / 21 章<br>56 节点 / 10,385 句 | 22 组<br>72 张 | 384×216 q51<br>5 fps (623 帧) | 2,246 字形<br>(`0` 缺字) | [Releases `sorairo-v0.1.2`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/sorairo-v0.1.2) |
| **Episode 3**<br>《9-nine- 春色春恋春熙风》 | [`nine-haruiro-rw5/`](nine-haruiro-rw5/) | `9,876,049 B`<br>(`9.42 MiB`) | 48 剧本 / 15 章<br>78 节点 / 10,659 句 | 18 组<br>100 张 | 384×216 q51<br>5 fps (493 帧) | 2,426 字形<br>(`0` 缺字) | [Releases `haruiro-v0.1.2`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/haruiro-v0.1.2) |
| **Episode 4**<br>《9-nine- 雪色雪花雪之痕》 | [`nine-yukiiro-rw5/`](nine-yukiiro-rw5/) | `9,849,489 B`<br>(`9.39 MiB`) | 52 剧本 / 23 章<br>212 节点 / 12,665 句 | 19 组<br>108 张 | 320×180 q50<br>5 fps (551 帧) | 2,461 字形<br>(`0` 缺字) | [Releases `yukiiro-v0.1.2`](https://github.com/xuanyide01/9-nine-rw5/releases/tag/yukiiro-v0.1.2) |

---

## 共同设计规格与专项优化

- **纯非 R18 中文主线（`XRated=false`）与零语音**：严格剔除原版 `adult.xp3*` 与 `voice.xp3`，包内零 R18 资源与零语音开关；对齐 KiriKiri `eval: "!checkAdult()"` / `sf.age_version==0` 剧情与分支条件（完整支持 Ep4 `D02` 3 分枝与 `D20` 4 分枝全收集条件判定）。
- **`< 10 MB` 总包与运行期内存上限**：
  - 全 CG / 背景、标题主视觉与 OP 影片按单包 `< 10,000,000 B` 动态定标画质；立绘与 `256×256` 表情图集统一采用 256 色 PNG；
  - 剧本分装为 `≤ 20 KiB` 紧凑增量 JSON 分片（单块最大 `20,478 B`），连续同图帧复用 `art` 引用；`if="{{mode === '...'}}"` 严格卸载非活动界面，返回标题主动清理画廊/存档/舞台缓存。
- **9-nine- 原作风格 UI 与 3 CG 解锁机制**：
  - 标题界面保留原作竖排 9-nine- Logo 与右下角 5 枚斜切按钮（`New Game`、`Load Game`、`Config`、`Gallery`、`End Game`）；
  - 标题 3 张主视觉严格按原作通关进度解锁并首次自动切换（未通关前隐藏右上角切换条，仅在已解锁范围内切换）。
- **Gallery 鉴赏统一入口**：统一收纳 **CG 鉴赏**、**章节目录**（章节试读不污染主线通关状态）与 **OP MOVIE**。
- **统一音乐与响度匹配**：全系列精简为仅 2 轨 `36 kbps` Opus——`title-bgm.opus`（`-11.03 LUFS`）与经两阶段 EBU R128 响度对齐后的 `opening-bgm.opus`（`-10.45` ~ `-10.50 LUFS`）。音乐**仅在标题界面、由标题直接进入的二级界面以及 OP 播放**；点击 `New Game`、读档入局或章节直达后保持完全静音（含阅读菜单与局内存读档）。
- **中文本地化与立绘修复（`v0.1.2` 重点）**：
  - **补丁文本清洗与排版**：修正官方汉化补丁繁转简错译（如 `用户`→`使用者`、`香阪`→`香坂`、`世界的文本` 等）、注音符号转拼音、全角英数半角化与硬断行；对话区内置完整中文/日语头尾禁则换行；采用 `SourceHanSansSC-Regular.otf`（预烘焙 `locl ZHS` 居中破折号等标点，`desubroutinize=True`、`hinting=False`、`globalSubrs=0`）使标点高度贴合简体基线。
  - **立绘进退场与 `v0.1.2` 防叠加去重修复**：修正退场再登场残留 `posName="消"` 问题；补入 `filter_duplicate_chars` 统一剔除**同角色带 `clip` 遮罩裁切特写叠绘**（如 Ep2 `b18_2a` `天`/`天２`、Ep4 `d08a`）、**`ypos >= 120` 局部特写叠绘**（Ep3 `c03a`）、**模糊背景重复层**（Ep3 `c03c`）及**同位表情过渡叠绘**（Ep4 `d05a#235`），并将与主立绘间距 `< 260px` 的跨角色 `cutin` 遮罩框侧移至 `±300` 避免重叠，同时保留合法剧情站位。

---

## 目录结构

```text
9-nine-rw5/
├── docs/screenshots/          # 4 款移植实机标题界面截图（Xiaomi Vela Watch 5 模拟器实拍）
├── nine-kokoiro-rw5/          # Ep1 九次九日九重色（源码 src/、测试 tests/、工具 tools/、元数据 converted/、报告 reports/）
├── nine-sorairo-rw5/          # Ep2 天色天歌天籁音
├── nine-haruiro-rw5/          # Ep3 春色春恋春熙风
├── nine-yukiiro-rw5/          # Ep4 雪色雪花雪之痕
├── .gitignore
└── README.md
```

---

## 本地测试、构建与验包复现

> 工具链要求：`Node.js`、`Python 3`（含 `Pillow`、`fontTools`）与固定 **`aiot-toolkit 1.1.0`**（切勿升级，已内嵌 PNG/JPEG 无损直通与 r1 重签名）。

进入对应作品目录（以 `nine-sorairo-rw5` 为例）：

```powershell
cd nine-sorairo-rw5

# 1. 运行剧情引擎与 UI 自动化测试
node --test tests/engine.test.cjs tests/ui.test.cjs

# 2. 使用 aiot-toolkit 1.1.0 编译并重签名生成 .rpk / .bin 至 dist/
node tools/build.cjs

# 3. 独立二次验包审计（ZIP CRC、内外层签名、全文件摘要、图像解码、全字库覆盖、零 R18/语音）
python tools/audit_package.py
```

---

## 全系列 `v0.1.2` 验证记录

| 作品 | 包名 | 自动化单测 | 二次验包审计 | Vela Watch 5 模拟器实测 | RPK SHA-256 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Episode 1 《9-nine- 九次九日九重色》 | `com.antigravity.nine_kokoiro.rw5` | `15/15 PASS` | `PASS` (`0` R18/语音) | `PASS` (`0` 错误) | `ea18d177fd86440230ece67a55581024e9a2761ac9358a31cb5a323f281ac380` |
| Episode 2 《9-nine- 天色天歌天籁音》 | `com.antigravity.nine_sorairo.rw5` | `13/13 PASS` | `PASS` (`0` R18/语音) | `PASS` (`0` 错误) | `f995f33c84f99c411b010879562eab93a80c1d8cdb2ccc52dce58e8a87a0ab2e` |
| Episode 3 《9-nine- 春色春恋春熙风》 | `com.antigravity.nine_haruiro.rw5` | `13/13 PASS` | `PASS` (`0` R18/语音) | `PASS` (`0` 错误) | `4b2cd1a50c515cf556654c51379b0a3537805a5f5facd3676ed0cd0f3ac6e11a` |
| Episode 4 《9-nine- 雪色雪花雪之痕》 | `com.antigravity.nine_yukiiro.rw5` | `13/13 PASS` | `PASS` (`0` R18/语音) | `PASS` (`0` 错误) | `1ee44bdde7768f26613aca26a19a72adca6ead44b529814e897acc48a184ff8b` |

> **验证边界说明**：4 部作品均已通过源码单元测试、RPK 静态审计与官方 Xiaomi Vela Watch 5（`432×514`，`128 MB RAM`）模拟器安装及全链路自动 Walkthrough（0 panic / 0 JS 错误 / 0 样式错误 / 0 缺图 / 0 缺字）；**尚未在 REDMI Watch 5 实体手表真机上安装测试（`physicalDeviceTested: false`）**。

---

## 手表安装与升级说明

- 本合集产物均为 **Xiaomi Vela 快应用（QuickApp / 小程序）**，请前往上方对应作品的 **[Releases](https://github.com/xuanyide01/9-nine-rw5/releases)** 下载 `.rpk` 安装包（或同字节的 `.bin` 本地蓝牙传输包）通过快应用工具 / 表盘自定义工具安装，**请勿提交到限制 4 MB 的表盘安装通道**。
- 若从旧版（如 `v0.1.1`）覆盖升级时提示空间不足或安装失败，请先在手表端停止并卸载对应旧包（`com.antigravity.nine_*`），再重新安装 `v0.1.2` 安装包；存档键名分别独立（`nine_kokoiro_rw5_*` / `nine_sorairo_rw5_*` / `nine_haruiro_rw5_*` / `nine_yukiiro_rw5_*`），4 部互不冲突可同时安装游玩。
