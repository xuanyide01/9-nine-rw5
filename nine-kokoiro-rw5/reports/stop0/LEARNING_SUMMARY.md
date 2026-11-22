# 《9-nine- 九次九日九重色》→ REDMI Watch 5 学习摘要

基于已完成参考工程 `E:\Antigravity\cafestella-rw5\`（完整交付）、`E:\Antigravity\ginka-rw5\HANDOFF.md`（阶段 0 流程）及 `D:\codex\移植项目\senren-rw5\源码\`（UI/存档/构建骨架），结合对 9-nine- 原作 `data.xp3`/`evimage.xp3`/`fgimage.xp3`/`video.xp3`/`steam.xp3` 及汉化补丁 `unencrypted.xp3` 的实测解包，明确本项目的复用、改动与 UI 素材来源如下。

## 1. 直接复用什么（代码结构与工程基线）

- **阅读器核心代码骨架**（复用 `cafestella-rw5/src/` + `senren-rw5/src/`）：
  - `engine.js`（稳定节点 ID + `migrations` 存档迁移）、`chunk-codec.js`（增量剧情分片解码，单块 `≤ 28 KiB`）、`auto-reader.js`（3 档自动阅读）、`opening.js`（OP 抽帧与时间轴播放器）、`title-music.js`（标题曲/目录曲/OP 曲防 EOF 恢复与状态管理）、30 槽位存档与设置持久化（键前缀改为 `nine_kokoiro_rw5_`）。
- **构建、打包、字体与审计管线**（复用 `cafestella-rw5/tools/` + `senren-rw5/tools/`）：
  - 固定 **`aiot-toolkit 1.1.0`** 构建 + `repack-rpk.cjs`（PNG 无损直通与 r1 重签名）+ `audit_package.py`（ZIP CRC、内外层签名、全文件 SHA-256、图像尺寸解码、字库全覆盖）。
  - 字体子集化严格沿用 `desubroutinize=True` + `hinting=False`（消除 CFF 全局子程序空框坑）。
  - 立绘管线沿用 `DecodeTlgBatch`（GARbro `TlgFormat` 批量转 PNG）+ 身体底图 + `256×256` 量化表情图集；静态 CG/BG 统一 `432×286` JPEG `q22`；OP 抽帧 JPEG + 32–48 kbps Opus 音频；包体严格控制 `< 25,000,000 B`、条目 `≤ 4,100`。
- **PSB 反编译工具**：直接复用 `E:\Antigravity\tools\downloads\FreeMote\PsbDecompile.exe`（已验证可无损反编译 `a01.txt.scn` 与 `uipsd/*.pimg`）。

## 2. 本项目需要改动什么

1. **归档加密与索引解包层（关键差异）**：
   - CafeStella / GINKA 为 KiriKiri Z `CxdecV2 + Hxv4`；**9-nine- Steam 版为经典 `CxEncryption`**（`9 -Nine-:Episode 1`，`mask=299, offset=1963`），文件名哈希为 `MD5(ASCII-only lower UTF-16LE)` 且全量明文文件名内嵌于 XP3 顶级 `hnfn` 块，已编写零外部依赖纯 Python 解包器 `tools/nine_cx.py`。
2. **剧本来源与语言合并**：
   - 原作 `data.xp3/scn/a01..a17.txt.scn`（17 个）为单语日文 PSB v3，中文字幕来自汉化补丁 `unencrypted.xp3` 的 17 个同名 `a01..a17.txt.scn`（无 `languages` 多语槽位）；Stop 1 需逐剧本核对 17 个中文脚本相对日文原版的场景/文本覆盖率并显式汇报缺口。
3. **无 R18 / 无语音裁剪**：
   - 严格走 `XRated=false` 路径，彻底不碰 `adult.xp3` / `adult.xp3.sig` 与 `voice.xp3`，移除所有语音开关、H 分支、成人插槽与成人画廊占位。
4. **立绘分层格式差异**：
   - 9-nine- 的 `fgimage.xp3` 使用 `info/<角色名>.sinfo` + `<角色>/<角色>_<组>.txt`（`SimpleCrypt` 文本）+ 604 张 `TLG5` 图层（而非 GINKA/CafeStella 的 `TJS/4s0` `.pbd` 二进制），Stop 1 立绘规划脚本按 `.sinfo`/`.txt` 格式适配。
5. **音频与 OP 源格式**：
   - 原作 BGM 为 `data.xp3/bgm/bgm01..14.ogg` + `OP_Short.ogg`（Vorbis）；OP 视频为 `video.xp3#8` `nine_OP.mpg`（MPEG-PS），Stop 1 用 ffmpeg 抽帧并把标题曲/目录曲/OP 曲转为 32–48 kbps Opus。
6. **视觉与交互全量重写为 9-nine- 原作风格**（不复用千恋/CafeStella 任何视觉图与配色）。

## 3. 9-nine- UI 从哪些原作资源重建（全量已定位在 `data.xp3`）

| Watch 5 界面部件 | 原作 `data.xp3` 精确资源路径 | 说明 |
|---|---|---|
| **标题画面背景** | `image/title_bg.png`、`image/title_bg2.png`、`image/title_bg3.png`（及 `uipsd/title.pimg` 图层 `BG`） | 原作自带 3 张标题主视觉（支持 `bgselect_1/2/3` 风格切换） |
| **标题 Logo 与菜单按钮** | `uipsd/title.pimg`（`1280×720`, 31 层：`@logo/lay`、`@New Game_off/over`、`@Load Game_off/over`、`@Gallery_off/over`、`@Config_off/over`、`@End Game_off/over`、`bgselect_*`） | 提取 9-nine- 原作竖排 Logo 与斜切风按钮切片重排至 432×514 |
| **对话框与翻页光标** | `uipsd/cn/message_cn.pimg`、`main/clickglyph.png`、`system/PageBreak_a.png` | 官方内置中文版对话框样式、色板与按键图标 |
| **选项条** | `main/select_normal.png`、`main/select_over.png` | 原作标准/悬停选项条，按 432px 宽度重裁适配 |
| **存读档 / 目录 / 履历 / 鉴赏 / 设置 / 弹窗** | `uipsd/cn/file_load_cn.pimg`、`file_save_cn.pimg`、`extra_cn.pimg`、`backlog_cn.pimg`、`conf_cn.pimg`、`conf_mes_cn.pimg`、`conf_sys_cn.pimg`、`dialog_cn.pimg`、`quickconf_cn.pimg`、`thum/thum_ev*.png`、`thum/thum_mv_op.png` | 全部从 `uipsd/cn/` 官方中文图集提取配色、标题头、列表项底框与 CG 缩略图 |
| **应用图标（192×192 圆形）** | `image/title_bg.png` 或 `evimage.xp3` / `fgimage.xp3` 主角九條都高分辨率无损源图 | 裁剪九條都特写并生成四角透明 192×192 RGBA 圆形图标 |
| **内嵌字体** | `font/SourceHanSansTC-Medium.otf`（`data.xp3#123`，原作 `syslangtext_cn.ini` 指定中文字体） | Stop 1 核验简体全字符覆盖（若缺简体异体字形则交叉比对思源黑体 SC），子集化强制 `desubroutinize=True` + `hinting=False` |
