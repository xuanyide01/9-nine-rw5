# Stop 0 交付报告：保护方案判定与可复现解包

> 项目：`com.antigravity.nine_kokoiro.rw5`（《9-nine- 九次九日九重色》REDMI Watch 5 移植）  
> 只读来源：`G:\SteamLibrary\steamapps\common\nine_kokoiro`（6 个基础归档）、`I:\galgame\补丁\9-nine-九次九日九重色\unencrypted.xp3`（仅读未加密汉化包，未触碰 `adult.xp3` / `adult.xp3.sig`）。

## 1. 保护方案判定（对比 CafeStella / 千恋）

| 维度 | CafeStella / GINKA | 千恋＊万花 | **9-nine- Steam（实测结论）** |
|---|---|---|---|
| 流加密算法 | KiriKiri Z `CxdecV2` + `Hxv4` | 经典 `CxEncryption` | **经典 `CxEncryption`**（非 Hxv4、非 CxdecV2） |
| 方案配置 | `PackinOne` Hxv4 + Argon2i/ChaCha | `SenrenBanka` Cx + `sen:` 表 | **`9 -Nine-:Episode 1`**（`9nine_ep1_sekai.bin`） |
| 核心参数 | `filterKey` + `Xoroshiro128++/**` | 独立 Cx 参数 | `mask = 299` (`0x12B`)、`offset = 1963` (`0x7AB`)、`prologOrder = [0,2,1]`、`oddBranchOrder = [4,5,0,2,1,3]`、`evenBranchOrder = [5,7,1,6,3,2,0,4]`、1024-dword `ControlBlock` |
| 索引文件名混淆 | SipHash-2-4 + BLAKE2s-256 (`Hxv4`) | `sen:` 压缩名表 | `File.info.name` 为 **`MD5(ASCII-only lower UTF-16LE)`**（注意：仅 ASCII `A-Z` 转小写，全角 `Ａ-Ｚ` 保持不变），且全量明文路径直接存于顶级 **`hnfn`** 块 |
| 特殊条目 | `倀` 假条目 + 诱饵 `startup.tjs` | 诱饵条目 | 每包索引 0 为 `flags=0` 明文反解包警告（`0a784000...`）；`data.xp3#1` 为 `flags=0x80000000` 明文诱饵 `startup.tjs`（316 B `TJS2100`）；`data.xp3#625` 为真实加密 `startup.tjs`（1,300 B `TJS2100`） |
| 二次封装格式 | `SimpleCrypt` / `TJS2100` / `TJS/4s0` / `PSB` / `TLG5` | `PSB` / `TLG5` / `SimpleCrypt` | `SimpleCrypt`（`\xfe\xfe\x00/\x01/\x02`）、`TJS2100`、`PSB v3`（`.txt.scn` / `.pimg`）、`PNG`、`TLG5`、`OGG_VORBIS`、`AJPM`、MPEG-PS（`nine_OP.mpg`/`nine_ED.mpg`）、`OTF`/`TTF` |

## 2. 产物与可复现命令

- 参数文件：[`nine_cx_params.json`](file:///E:/Antigravity/nine-kokoiro-rw5/reports/stop0/nine_cx_params.json)
- 零外部依赖纯 Python 解密/探测/解包工具：[`nine_cx.py`](file:///E:/Antigravity/nine-kokoiro-rw5/tools/nine_cx.py)
- 原始探针与补丁只读提取脚本：[`probe_source.py`](file:///E:/Antigravity/nine-kokoiro-rw5/tools/probe_source.py)
- 全归档名表：[`name-map.json`](file:///E:/Antigravity/nine-kokoiro-rw5/reports/stop0/name-map.json)
- 归档汇总与随机 20 校验：[`probed_archives_summary.json`](file:///E:/Antigravity/nine-kokoiro-rw5/reports/stop0/probed_archives_summary.json)、[`verification_20_entries.json`](file:///E:/Antigravity/nine-kokoiro-rw5/reports/stop0/verification_20_entries.json)

```powershell
# 1) 离线自检（校验 sample_ev103a.enc -> 合法 1280x720 RGBA PNG，Adler-32 = 0xd5b2b5bb）
python E:\Antigravity\nine-kokoiro-rw5\tools\nine_cx.py selftest

# 2) 全 6 归档只读探测、Adler-32 校验、生成 name-map.json 与随机 20 条目校验
python E:\Antigravity\nine-kokoiro-rw5\tools\nine_cx.py probe

# 3) 按名或按序号可复现抽取任意归档文件（拒绝 adult* 归档）
python E:\Antigravity\nine-kokoiro-rw5\tools\nine_cx.py extract evimage.xp3 E:\Antigravity\nine-kokoiro-rw5\probe\out ev103a.png
python E:\Antigravity\nine-kokoiro-rw5\tools\nine_cx.py extract data.xp3 E:\Antigravity\nine-kokoiro-rw5\probe\out 530,941
```

## 3. 校验统计（全量 + 随机 20 + 可读性）

| 归档 | 字节 | 真实条目 | `MD5(UTF-16LE)` 命中 | 最终命名率 | Adler-32 校验 | 主要格式 |
|---|---:|---:|---:|---:|---:|---|
| `data.xp3` | 582,295,224 | 943 | 942 / 943（余 1 为明文诱饵 `startup.tjs`） | **100.00%** | **943 / 943** | PNG 384, TJS2100 185, SimpleCrypt 163, OGG 93, PSB 70, TLG5 17, ASCII 15, OTF 10, AJPM 4, TTF 2 |
| `evimage.xp3` | 298,273,400 | 126 | **126 / 126** | **100.00%** | **126 / 126** | PNG 124, SimpleCrypt 1, TLG5 1 |
| `fgimage.xp3` | 199,627,329 | 723 | **723 / 723** | **100.00%** | **723 / 723** | TLG5 604, SimpleCrypt 119 |
| `video.xp3` | 1,104,394,348 | 17 | **17 / 17** | **100.00%** | **17 / 17** | AJPM 9, PNG 6, MPEG-PS 2 (`nine_OP.mpg`, `nine_ED.mpg`) |
| `voice.xp3` | 501,761,558 | 5,256 | **5,256 / 5,256** | **100.00%** | 10 / 10（抽检，移植不纳入语音） | OGG_VORBIS |
| `steam.xp3` | 13,455 | 3 | **3 / 3** | **100.00%** | **3 / 3** | TJS2100 2, SimpleCrypt 1 |
| **合计** | **2,686,377,314** | **7,068** | **7,067 / 7,068 (99.99%)** | **7,068 / 7,068 (100%)** | **1,822 / 1,822 (0 误差)** | — |

- **随机 20 条目校验**（`verification_20_entries.json`，seed `20261121`，跨 `data/evimage/fgimage/video/steam`）：**20 / 20 Adler-32 全部通过**。
- **`ev103a.png` 验证**：`evimage.xp3#8`，1,265,105 B，Adler-32 `0xd5b2b5bb` 精确匹配，Pillow `Image.open().load()` 验证为合法 **1280×720 RGBA PNG**。
- **可读性验证**：
  - `SimpleCrypt` 解码验证：`scenario/!scnlist.txt`（确认全作共 `A01.txt`–`A17.txt` 17 个剧本）、`main/cglist.csv`、`main/soundlist.csv`、`main/Config.tjs` 全部明文可读。
  - `PSB v3` 反编译验证：`FreeMote\PsbDecompile.exe` 成功解开 `data.xp3` 的 `scn/a01.txt.scn`（11 scenes）、`uipsd/title.pimg`（1280×720, 31 图层）及补丁 `unencrypted.xp3` 的 `a01.txt.scn`（11 scenes）。
- **未命中回退方案**：当前 `hnfn + MD5(ASCII-lower UTF-16LE)` 已达 100% 命名；`name-map.json` 仍按规范保留两级回退：① 固定序号寻址 `fallbackId = "<archive>#<index>"`（`nine_cx.py extract <arc> <out> <index>` 直接抽取）；② 运行期 O(1) `md5_utf16le(filename)` 哈希查 `rawName` 定位。
- **汉化补丁提取**：已只读提取 `unencrypted.xp3` 全部 22 个文件至 `probe/patch_unencrypted/`（17 个 `a01..a17.txt.scn` + `custom.tjs` + `help_conf_cn.txt` + `syslangtext_{cn,en,jp}.ini`）；`adult.xp3` / `adult.xp3.sig` 全程未触碰、未复制。
