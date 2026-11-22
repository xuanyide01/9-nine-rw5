# Stop 1 交付报告：数据编译、汉化覆盖率与体积/内存预算表

> 项目：`com.antigravity.nine_kokoiro.rw5`（《9-nine- 九次九日九重色》REDMI Watch 5 432×514 移植）  
> 阶段状态：**Stop 1 已完成并通过全量校验**（[`verification.json`](file:///E:/Antigravity/nine-kokoiro-rw5/reports/stop1/verification.json)：`PASS`），等待验收后进入 Stop 2。

---

## 1. 汉化覆盖率核对（[`coverage_report.json`](file:///E:/Antigravity/nine-kokoiro-rw5/reports/stop1/coverage_report.json)）

逐本比对补丁 `I:\galgame\补丁\9-nine-九次九日九重色\unencrypted.xp3` 与原作 `data.xp3/scn/` 全部 **17 个**剧本（`a01.txt`–`a17.txt`）：
- **全量覆盖**：**17 / 17** 剧本、**80 / 80** 场景、**9,327 / 9,327** 句文本 **100.00%** 命中简体中文槽位（`missingCnTotal = 0`，无缺漏章节或静默丢场景）。
- **非 R18 路径裁剪（`XRated = false`）**：按任务书“只做非 R18 版本”要求，沿 `checkAdult() == false` 路径编译 **74 个活跃场景**（**8,049 句**文本、**9 个选项**、**2 个结局**〔一周目轮回终点 `loop1` + 二周目九條都真结局 `true`〕）；明确排除 **6 个仅 `XRated=true` 可达场景**（`a13*a13_1_b`、`a13*dummy1`、`a14*a14_1_b`、`a14*dummy1`、`a17*a17_1_b`、`a17*dummy1`，合计 1,278 句，均引用 `adult.xp3` H CG），全程未触碰 `adult.xp3*`。

---

## 2. 编译产物清单

| 类别 | 产物路径 | 实测指标 |
|---|---|---|
| 剧情图与选项/结局 | `converted/graph.json`, `src/common/graph.js` | **74** 节点、**17** 章、**9** 选项、**2** 结局（`loop_my` 周目状态机 + `likable_my`/`bad_route_my` 分歧）、`graph.js` 仅 **15,559 B** |
| 剧情增量分片 | `src/common/story/00/00.txt` .. `01/40.txt` | **8,049** 条记录，**89** 个分片，单分片上限 **≤ 20 KiB**（实测最大 **20,476 B** ≤ 28 KiB） |
| 图像 / CG / 画廊 | `converted/image-map.json`, `converted/gallery.json`, `src/common/gallery.txt`, `src/common/images/` | **375 / 375** 图像请求 100% 解析（`unresolved = 0`）；画廊完整收录 `cglist.csv`（16 组）+ `sdcglist.csv`（6 组，含 `sd_m01_asi` 合成）共 **22 组 / 73 张**（`≤ 432×243` JPEG `q=22`） |
| 立绘与表情图集 | `reports/stop1/portrait-plan.json`, `src/common/images/*.png`, `src/common/faces/00/*.png` | **241 / 241** 立绘组合（9 名角色，130 张 level-3 TLG5 全解码，0 缺失）→ **34** 张 200 色身体底图（243 px 高，吉祥物 156 px）+ **191** 个表情补丁打包为 **9 张 256×256** 200 色图集 |
| 原作 9-nine- UI 与图标 | `src/common/ui/`, `src/common/logo.png`, `converted/ui-assets.json` | **14** 个文件（152,150 B）：3 张主视觉标题背景（`432×514`）、`title.pimg` 原作竖排 Logo 与 5 枚按键、`select_normal/over` 选项条、`message_cn.pimg` 铭牌、`clickglyph` 光标、`192×192 RGBA` 九條都圆形图标 |
| OP 抽帧与时间轴 | `src/common/opening/`, `converted/opening/timeline.json` | 来自 `video.xp3#8` (`nine_OP.mpg`)：**224×126** JPEG (`q=30`) @ **5 fps**，**500** 帧，时长 **99,910 ms** |
| 标题曲 / 目录曲 / OP 曲 | `src/common/title-bgm.opus`, `menu-bgm.opus`, `opening-bgm.opus` | `bgm01.ogg`（85.42s）、`bgm03.ogg`（118.01s）、`nine_OP.mpg` 音轨（99.92s），统一 **36 kbps Opus** |
| 字体子集 | `src/common/nine-text.otf`, `reports/stop1/text-font.json` | 源字体 `data.xp3#123` (`SourceHanSansTC-Medium.otf`)；`desubroutinize=True`、`hinting=False`、`globalSubrs=0`；**2,184** 码位 / **2,185** 字形，实测 **20,540** 条全量字符串 **0 缺字**，**418,996 B** |

---

## 3. 体积预算表与 10 MB 内存预算（[`budget.json`](file:///E:/Antigravity/nine-kokoiro-rw5/reports/stop1/budget.json)）

### 3.1 包体体积（目标 < 25,000,000 B，条目 ≤ 4,100）

| 子项 | 条目数 | 原始字节 | ZIP 压缩后字节 | 占比（相对 25 MB） |
|---|---:|---:|---:|---:|
| 静态图（BG / EV CG / SD CG JPEG q22） | 141 | 1,164,494 | 1,169,803 | 4.68% |
| 立绘身体底图（200 色 PNG） | 34 | 511,403 | 515,805 | 2.06% |
| 表情图集（256×256 200 色 PNG） | 9 | 143,890 | 143,140 | 0.57% |
| 9-nine- UI 素材 + `192×192` 图标 | 14 | 152,150 | 153,090 | 0.61% |
| OP 帧序列（500 帧 224×126 JPEG q30） | 500 | 891,994 | 911,913 | 3.65% |
| **图像小计** | **698** | **2,863,931** | **2,893,751** | **11.58%** |
| 音频（3 首 36 kbps Opus） | 3 | 1,553,871 | 1,552,127 | 6.21% |
| 剧情分片（89 片 ≤ 20 KiB） | 89 | 898,271 | 265,870 | 1.06% |
| `graph.js` + `gallery.txt` + `nine-text.otf` | 3 | 437,529 | 371,761 | 1.49% |
| **Stop 1 实测合计** | **793** | **5,753,602** | **5,083,355** | **20.33%** |
| Stop 2 前端代码 / manifest 预估 | ~20 | ~120,000 | ~120,000 | 0.48% |
| **预计总包体（余量极充裕）** | **813**（≤ 4,100） | — | **5,203,355**（< 25 MB） | **20.81%** |

### 3.2 10 MB 运行时内存控制评估

- **峰值解码资源估算**：最坏 3 人同屏场景 = 1 张背景（`432×243×4 ≈ 410 KB`）+ 3 张立绘底图（`~626 KB`）+ 3 张 `256×256` 表情图集（`768 KB`）+ 子集字体（`409 KB`）+ `graph.js` 与单块 `≤ 20 KiB` 剧情分片（`~350 KB`）≈ **2.57 MiB**；标题界面单张背景 `432×514×4 ≈ 867 KB`；OP 单帧 `224×126×4 ≈ 110 KB`。所有静态与增量设计均远低于 **10 MB** 内存上限。

---

## 4. 校验结果（[`verification.json`](file:///E:/Antigravity/nine-kokoiro-rw5/reports/stop1/verification.json)）

- `verify_stop1.py` 全部断言 `PASS`：74 节点、89 分片（最大 20,476 B）、375/375 图像映射、22 组 / 73 张画廊图、184 张输出图片解码及尺寸检查（全部 `≤ 432×286`，仅 3 张标题图 `432×514`）、500 帧 OP（`224×126`）、3 轨 `OggS` 头校验、20,540 条字符串 0 缺字。
