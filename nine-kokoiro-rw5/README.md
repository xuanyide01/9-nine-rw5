# 《9-nine- 九次九日九重色》REDMI Watch 5 移植版

将视觉小说《9-nine- 九次九日九重色》（*9 -Nine-:Episode 1*）独立移植至 **REDMI Watch 5**（小米 Vela QuickApp，`432×514`，运行期内存上限 `10 MB`）。

## 项目分工说明
- **GINKA** 阶段 0 由 **Antigravity** 完成；
- **CafeStella（星光咖啡馆与死神之蝶）** 全部由 **Antigravity** 完成；
- **本项目（《9-nine- 九次九日九重色》REDMI Watch 5）** 由 **Antigravity** 独立完成（涵盖 Stop 0 加密逆向与解包、Stop 1 剧本与资源编译、Stop 2 阅读器与 9-nine- 视觉重建、Stop 3 构建与二次验包交付）。

## 基本规格
- **包名**：`com.antigravity.nine_kokoiro.rw5`
- **应用名**：`9-nine- 九次九日九重色`
- **版本**：`0.1.2`（`versionCode: 3`）
- **目标设备**：仅 REDMI Watch 5（`432×514`）
- **构建工具链**：固定 `aiot-toolkit 1.1.0`（未升级，带 PNG/JPEG 无损直通钩子与 r1 重签名）
- **实测产物**：`9,920,737 B`（`9.46 MiB`，严格 `< 10,000,000 B` / `10 MB` 总包上限），`931` 条目（远低于 `4,100` 上限）

## 内容与特性
- **纯非 R18 中文主线（`XRated=false`）**：完整覆盖 17 个中文剧本（`a01..a17.txt`，`100%` 汉化覆盖），编译为 `74` 个活跃剧情节点、`8,049` 句正文、`9` 处选项、`2` 结局（一周目轮回终点 `loop1` + 二周目九條都真结局 `true`），分装为 `91` 个分片（单块最大 `20,478 B ≤ 28 KiB`）。严格排除 `adult.xp3` / `adult.xp3.sig` 与 `voice.xp3`，包内零 R18 / 零语音文件与开关。
- **中文补丁与排版专项修复**：
  - **补丁繁转简误差修正**：修正原版汉化补丁（`unencrypted.xp3`）误把 `"使用者"` 全局替换为 `"用户"`（`134` 处）、`"文字"` 替换为 `"文本"`（`"世界的文本"` / `"扭曲的文本"`）、`"香坂"` 替换为 `"香阪"`（`26` 处）、`"三年级生"` 替换为 `"三级年生"`，并将台词与说话人中的注音符号（`ㄒㄧㄤㄅㄢˇ`/`ㄔㄨㄣㄈㄥ`/`ㄐㄧㄝˊㄔㄥˊ`/`ㄒㄧㄧㄚˇ` 等）统一转为简体汉语拼音，半角化全角英数；
  - **空格换行与日语禁则换行**：重排 PC 端硬编码 `\n` / `\n\u3000` 断行并将残留全角空格转为空格；手表端 `384px` 对话区内置完整头禁则与尾禁则规则，消除句首孤立标点与行尾孤立开引号；
  - **简体中文标点基线对齐**：改用 `SourceHanSansSC-Regular.otf` 并预先将 GSUB `locl ZHS` 居中字形（含全角破折号 `—`）烘焙进 `cmap` 后子集化，使 `，。、` 等标点回归简体基线高度而非繁体居中高度。
- **立绘进退场与画质专项优化（总包 `< 10 MB` 精准画质分配）**：
  - **角色进退场、去重与层次修复**：修正 KiriKiri `KAGEnvCharacter` 在角色退场后再登场时残留 `posName="消"` 导致的 `448` 帧缺席问题；补入 `filter_duplicate_chars` 立绘防叠加过滤与带 `clip` 裁切特写侧移逻辑；同步采用 9-nine- 原作 `envinit.tjs` 精确水平坐标与 `(-zpos, order)` 前后层级排序；进入 OP 与选项界面时主动清空舞台缓存，杜绝残留立绘；
  - **总包 `< 10 MB` 内的最高画质分配**：CG/背景升级至 `JPEG q80`（`3,346,172 B`），标题 3 张主视觉升级至 `JPEG q80`，`34` 套立绘身体、`9` 张 `256×256` 表情图集与全部 UI 按钮/铭牌采用 `256` 色高质量 PNG（合计 `884,953 B`）；
  - **高清 OP**：OP（`nine_OP.mpg`）升级至 `384×216` `JPEG q70 @ 6 fps`（`599` 帧、`4,035,524 B`、`99.9s`，播放时卸载标题与正文舞台）。
- **9-nine- 原作风格 UI 与进度解锁重建**：
  - **标题界面与原作一致的 3 CG 解锁机制**：保留原作竖排 9-nine- Logo、右下角 5 枚原作斜切按钮（`New Game`、`Load Game`、`Config`、`Gallery`、`End Game`）；对齐 `custom.tjs` / `title.func`（`rm_normal` / `rm_clear` / `rm_allclear`）：初始仅解锁 BG 1 并隐藏右上角切换条（`unlockedBgCount < 2`）；通关一周目（`loop_my == 1`）解锁并首次自动切换 BG 2，切换条显示 `1 | 2`；二周目达成九條都真结局（`clear_true == 1` 且 `loop_my == 1`）解锁并首次自动切换 BG 3，切换条显示 `1 | 2 | 3`；系统设置仅在已解锁范围内循环切换；
  - **Gallery 鉴赏模式**：统一收纳 **CG 鉴赏**（`22` 组 / `73` 张差分）、**章节目录**（`17` 章直达预览，不污染主线通关标记）与 **OP MOVIE**（`599` 帧 `384×216 @ 6fps`，`99.9s`）；
  - **阅读界面**：顶贴 `432×243` 舞台（背景 + 多人立绘 + 9 张 `256×256` 256 色表情图集拼合）+ 钴蓝/青光对话框（原作 `nameplate.png` 角色铭牌、`clickglyph.png` 翻页光标、`24/28` 字号、逐字速度、自动阅读、30 槽存读档含覆盖确认、上一句回退、安全跳章）+ 原作六角 `select-normal.png` 选项条。
- **音频设计**：移除菜单/鉴赏单独音轨（释放约 `625 KB` 并全部反哺画质），仅保留 2 轨 `36 kbps` Opus：`title-bgm.opus`（`452,607 B`，`-11.03 LUFS` / 均值 `-13.6 dB`，**仅在标题界面及由标题直接进入的读档 / 设置 / Gallery / CG 鉴赏 / 章节目录中播放**）与 `opening-bgm.opus`（`479,585 B`，经压缩 + 两阶段 EBU R128 响度匹配与峰值限幅后达 `-10.49 LUFS` / 均值 `-13.9 dB`，前奏与全曲响度对齐标题曲且不削波），合计 `932,192 B`。点击 New Game、章节直达、从标题读档进入游戏后立即停止音乐，阅读正文、选项、阅读菜单与局内存读档均保持静音；支持静音切换与播放异常恢复。
- **10 MB 内存约束保护**：
  - `if="{{mode === '...'}}"` 严格卸载非活动页面；
  - `chunk-codec.js` 复用未变化帧的 `art` 对象引用，减少 GC 与 DOM diff；
  - 返回标题（`toTitle()`）主动释放画廊、存档列表、剧本分片、立绘与背景引用；
- **字体防空框**：源自 `SourceHanSansSC-Regular.otf`（含 `locl ZHS` 烘焙），采用 `desubroutinize=True`、`hinting=False` 子集化，`globalSubrs = 0`，`2,172` 字形（`417,516 B`），经审计覆盖全包 `21,553` 条剧情与 UI 文本（缺失 `0` 字符）。

## 复现命令（在工程根目录 `E:\Antigravity\nine-kokoiro-rw5` 执行）
```powershell
# 1. 运行自动化单元测试（15/15）
node --test tests/engine.test.cjs tests/ui.test.cjs

# 2. 使用 aiot-toolkit 1.1.0 构建并重签名 .rpk / .bin
node tools/build.cjs

# 3. 独立二次验包审计（ZIP CRC、内外层签名、全文件摘要、图像解码、字形覆盖、零 R18/语音）
python tools/audit_package.py

# 4. 生成交付包 handoff-to-deepseek/ 与 SHA256SUMS.txt
python tools/package_handoff.py
```

## 验证边界说明
- 已验证：解包复现与 Adler-32/MD5 校验、剧本与资源全量覆盖、15 项引擎与 UI 自动化测试（含角色进退场回归）、3 张 1:1 视觉对照图、RPK 签名/CRC/摘要/解码/字体覆盖审计（全项 `PASS`）、**官方 Xiaomi Vela Watch 5 (432×514, 128 MB RAM) 模拟器安装与全链路实测（`PASS`，零 panic / 零 JS 错误 / 零 Unknown style / 零缺图，标题 3 CG 切换、Gallery、OP 与阅读画面均已实机截图验证）**。
- **未验证**：REDMI Watch 5 实体手表真机安装实测（`physicalDeviceTested: false`）。
