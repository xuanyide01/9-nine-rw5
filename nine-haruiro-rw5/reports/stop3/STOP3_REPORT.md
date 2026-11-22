# Stop 3 报告（总包 < 10 MB 移植版 + 模拟器实测通过）：9-nine- 春色春恋春熙风 · REDMI Watch 5

## 1. 完成项与关键数字
- **成品 `.rpk` / `.bin` 大小**：**`9,876,049 B`**（`9.42 MiB`，`v0.1.2` `versionCode: 3`，严格 `< 10,000,000 B`，预算利用率 `98.76%`），**`882`** 条目（≤ `4,100`），SHA-256 `4b2cd1a50c515cf556654c51379b0a3537805a5f5facd3676ed0cd0f3ac6e11a`；
- **剧本与图库覆盖**：`48` 个剧本、`15` 章、`78` 个活跃节点（排除 `11` 个 R18 场景）、`10,659` 句正文、`13` 处选项、`101` 个分片（最大 `20,473 B`），Gallery `18` 组 / `100` 张差分；
- **OP 影片与字体**：`384×216 JPEG q51 @ 5 fps`（`493` 帧、`3,027,848 B`、`98.62s`）；字体子集 `2,426` 字形（`473,184 B`，`globalSubrs = 0`，覆盖 `29,700` 条文本 `0` 缺字）；
- **音频与响度匹配**：`title-bgm.opus`（`452,607 B`，`-11.03 LUFS`）+ `opening-bgm.opus`（`443,258 B`，`-10.5 LUFS`），合计 **`895,865 B`**；仅标题及其直达界面与 OP 播放音乐；
- **单测、二次审计与模拟器实测**：
  - `verify_stop1.py` & `node --test`：**13/13 全部通过**；
  - `audit_package.py`：全项 **PASS**（`845` 签名文件、`735` 图像解码、0 个 `adult`/`voice` 文件）；
  - **官方 Xiaomi Vela Watch 5 (432×514, 128 MB RAM) 模拟器实测 `PASS`**：`onInstallResult: com.antigravity.nine_haruiro.rw5(success 0)`，运行于 `http://127.0.0.1:43202`，全程零 panic / 零 JS 错误 / 零样式错误 / 零缺图。

## 2. 产物绝对路径
- 虚拟机在线地址：`http://127.0.0.1:43202`
- 交付总目录：`E:\Antigravity\nine-haruiro-rw5\handoff-to-deepseek\`
- 安装包：`E:\Antigravity\nine-haruiro-rw5\handoff-to-deepseek\dist\nine-haruiro-rw5-v0.1.2.rpk`、`E:\Antigravity\nine-haruiro-rw5\handoff-to-deepseek\dist\nine-haruiro-rw5-v0.1.2.bin`
- 源码压缩包与校验：`E:\Antigravity\nine-haruiro-rw5\handoff-to-deepseek\nine-haruiro-rw5-v0.1.2-source.zip`、`E:\Antigravity\nine-haruiro-rw5\handoff-to-deepseek\SHA256SUMS.txt`、`E:\Antigravity\nine-haruiro-rw5\handoff-to-deepseek\README.md`
- 审计与实测报告：`E:\Antigravity\nine-haruiro-rw5\reports\package-audit.json`、`E:\Antigravity\nine-haruiro-rw5\reports\emulator-qa.json`

## 3. 未完成与未验证
- **未完成**：无。
- **未验证**：REDMI Watch 5 实体手表真机安装实测（`physicalDeviceTested: false`）。
