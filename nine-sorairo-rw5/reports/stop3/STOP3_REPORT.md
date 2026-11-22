# Stop 3 报告（总包 < 10 MB 移植版 + 模拟器实测通过）：9-nine- 天色天歌天籁音 · REDMI Watch 5

## 1. 完成项与关键数字
- **成品 `.rpk` / `.bin` 大小**：**`9,862,033 B`**（`9.41 MiB`，`v0.1.2` `versionCode: 3`，严格 `< 10,000,000 B`，预算利用率 `98.62%`），**`979`** 条目（≤ `4,100`），SHA-256 `f995f33c84f99c411b010879562eab93a80c1d8cdb2ccc52dce58e8a87a0ab2e`；
- **剧本与图库覆盖**：`36` 个剧本、`21` 章、`56` 个活跃节点（排除 `15` 个 R18 场景）、`10,385` 句正文、`7` 处选项、`87` 个分片（最大 `20,475 B`），Gallery `22` 组 / `72` 张差分；
- **OP 影片与字体**：`384×216 JPEG q51 @ 5 fps`（`623` 帧、`3,690,086 B`、`124.66s`）；字体子集 `2,246` 字形（`434,840 B`，`globalSubrs = 0`，覆盖 `27,244` 条文本 `0` 缺字）；
- **音频与响度匹配**：`title-bgm.opus`（`452,607 B`，`-11.03 LUFS`）+ `opening-bgm.opus`（`558,570 B`，`-10.45 LUFS`），合计 **`1,011,177 B`**；仅标题及其直达界面与 OP 播放音乐；
- **单测、二次审计与模拟器实测**：
  - `verify_stop1.py` & `node --test`：**13/13 全部通过**；
  - `audit_package.py`：全项 **PASS**（`943` 签名文件、`847` 图像解码、0 个 `adult`/`voice` 文件）；
  - **官方 Xiaomi Vela Watch 5 (432×514, 128 MB RAM) 模拟器实测 `PASS`**：`onInstallResult: com.antigravity.nine_sorairo.rw5(success 0)`，运行于 `http://127.0.0.1:43201`，全程零 panic / 零 JS 错误 / 零样式错误 / 零缺图。

## 2. 产物绝对路径
- 虚拟机在线地址：`http://127.0.0.1:43201`
- 交付总目录：`E:\Antigravity\nine-sorairo-rw5\handoff-to-deepseek\`
- 安装包：`E:\Antigravity\nine-sorairo-rw5\handoff-to-deepseek\dist\nine-sorairo-rw5-v0.1.2.rpk`、`E:\Antigravity\nine-sorairo-rw5\handoff-to-deepseek\dist\nine-sorairo-rw5-v0.1.2.bin`
- 源码压缩包与校验：`E:\Antigravity\nine-sorairo-rw5\handoff-to-deepseek\nine-sorairo-rw5-v0.1.2-source.zip`、`E:\Antigravity\nine-sorairo-rw5\handoff-to-deepseek\SHA256SUMS.txt`、`E:\Antigravity\nine-sorairo-rw5\handoff-to-deepseek\README.md`
- 审计与实测报告：`E:\Antigravity\nine-sorairo-rw5\reports\package-audit.json`、`E:\Antigravity\nine-sorairo-rw5\reports\emulator-qa.json`

## 3. 未完成与未验证
- **未完成**：无。
- **未验证**：REDMI Watch 5 实体手表真机安装实测（`physicalDeviceTested: false`）。
