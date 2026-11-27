# 9-nine- 雪色雪花雪之痕 轻量版 — REDMI Watch 5 轻量化移植版 (`< 4 MB`)

《9-nine- 雪色雪花雪之痕 轻量版》Xiaomi Vela (REDMI Watch 5 · 432×514) 轻量化移植工程（独立应用，可与标准版同时下载安装）。

## 轻量化特性

- **体积严格控制 `< 4 MB`**（`v0.1.0`）：移除全部背景音乐（`.opus`）与 OP 动画序列，保留完整剧情、分支选项、双结局、23 章章节目录、全部 CG 鉴赏与人物立绘/表情、30 个存档位、3 张标题主视觉解锁及防行首避头尾排版（Kinsoku）。
- **独立可共存包名**：`com.antigravity.nine_yukiiro_lite.rw5`（存储前缀 `nine_yukiiro_lite_rw5_`），不覆盖标准版进度与存档。
- **OP 节点无缝跳过**：阅读剧情遇到原作 OP 节点时自动跳过，直达后续对白。

## 构建与校验

```bash
node --test tests/engine.test.cjs tests/ui.test.cjs
node tools/build.cjs
python tools/audit_package.py
```

输出产物位于 `dist/nine-yukiiro-rw5-lite-v0.1.0.rpk` 与 `.bin`。
