"""Build Simplified Chinese baseline-aligned subset OTF font for 9-nine- RW5 (desubroutinize=True, hinting=False)."""
import json
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
EP = json.loads((ROOT / "episode.json").read_text("utf-8"))
# Use SourceHanSansSC (Simplified Chinese GB standard baseline punctuation) instead of SourceHanSansTC (centered ZHT commas/periods)
SOURCE_SC = Path(r"D:\codex\移植项目\shinuyakata-rw5\研究\NotoSansCJKsc-Regular.otf")
SOURCE_FALLBACK = ROOT / "probe" / "extracted" / "data" / "font" / "SourceHanSansJP-Regular.otf"
SOURCE = SOURCE_SC if SOURCE_SC.exists() else SOURCE_FALLBACK

OUT_FONT = ROOT / "src" / "common" / "nine-text.otf"
OUT_FONT.parent.mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)

chars = set(chr(x) for x in range(32, 127))


def collect(val):
    if isinstance(val, str):
        chars.update(val)
    elif isinstance(val, list):
        for x in val:
            collect(x)
    elif isinstance(val, dict):
        for x in val.values():
            collect(x)


for p in (ROOT / "src" / "common" / "story").rglob("*.txt"):
    collect(json.loads(p.read_text("utf-8")))
chars.update((ROOT / "converted" / "graph.json").read_text("utf-8"))
chars.update((ROOT / "converted" / "gallery.json").read_text("utf-8"))
chars.update((ROOT / "src" / "common" / "gallery.txt").read_text("utf-8"))

UI_STRINGS = (
    EP["name"] + EP["heroine"] +
    "9-nine- ARTEISIA开始游戏新游戏继续阅读读取存档保存存档"
    "章节目录鉴赏模式系统设置退出游戏开场动画ED动画标题背景标题曲上一句自动播放"
    "即时逐字标准大号关闭开启确认取消返回覆盖槽位空槽位快速存档快速读档"
    "一周目轮回终点真结局后日谈分枝观测特别篇苏菲堤雅未解锁已解锁已通关第页共个张节章条句"
    "正片事件Q版小剧场动画播完恢复播放暂停音量静音文本速度字号无语音"
    "从头来过删除清空重置默认确定进度试读预览模式不保存通关"
)
chars.update(UI_STRINGS)
index_ux = ROOT / "src" / "pages" / "index" / "index.ux"
if index_ux.exists():
    chars.update(index_ux.read_text("utf-8"))
chars.discard("\ufeff")

font = TTFont(SOURCE)
cmap = font.getBestCmap()

# Apply GSUB locl ZHS substitutions directly into cmap before subsetting so renderers
# that don't invoke OpenType GSUB (such as Vela/LVGL) still get proper ZHS punctuation height (e.g. U+2014 '—').
zhs_remaps = 0
if "GSUB" in font:
    gsub = font["GSUB"].table
    hani = next((s.Script for s in gsub.ScriptList.ScriptRecord if s.ScriptTag == "hani"), None)
    if hani:
        zhs = next((l.LangSys for l in hani.LangSysRecord if l.LangSysTag == "ZHS "), None)
        if zhs:
            zhs_map = {}
            for fi in zhs.FeatureIndex:
                fr = gsub.FeatureList.FeatureRecord[fi]
                if fr.FeatureTag == "locl":
                    for li in fr.Feature.LookupListIndex:
                        for st in gsub.LookupList.Lookup[li].SubTable:
                            if hasattr(st, "mapping"):
                                zhs_map.update(st.mapping)
            # Only remap punctuation & symbol codepoints directly in cmap (keep standard Hanzi or remap full ZHS set)
            for table in font["cmap"].tables:
                if not hasattr(table, "cmap"):
                    continue
                for cp, gn in list(table.cmap.items()):
                    if gn in zhs_map:
                        table.cmap[cp] = zhs_map[gn]
                        zhs_remaps += 1

cmap = font.getBestCmap()
missing = sorted(c for c in chars if not c.isspace() and ord(c) >= 32 and ord(c) not in cmap)
coverage = {ord(c) for c in chars if ord(c) >= 32 and (not c.isspace() or c == " ") and ord(c) in cmap}

options = subset.Options()
options.layout_features = []
options.drop_tables += ["BASE", "GSUB", "GPOS", "VORG", "vhea", "vmtx"]
options.desubroutinize = True
options.hinting = False

subsetter = subset.Subsetter(options=options)
subsetter.populate(unicodes=coverage)
subsetter.subset(font)

for name in font["name"].names:
    if name.nameID in (1, 3, 4, 6, 16):
        name.string = "NineArteisiaWatchText".encode(name.getEncoding(), errors="replace")
if "CFF " in font:
    font["CFF "].cff.fontNames = ["NineArteisiaWatchText"]

font.save(OUT_FONT)
out_tt = TTFont(OUT_FONT)
verify_cmap = set(out_tt.getBestCmap())
gsubr_count = len(out_tt["CFF "].cff.GlobalSubrs) if "CFF " in out_tt else 0
assert coverage <= verify_cmap, "Subset cmap mismatch!"
assert gsubr_count == 0, f"Expected 0 globalSubrs after desubroutinize, got {gsubr_count}"

report = {
    "font": "NineEp2WatchText",
    "sourceArchive": "cafestella data.xp3#31 (SourceHanSansSC-Regular.otf, ZHS baseline punctuation + baked locl ZHS)",
    "zhsLoclCmapRemaps": zhs_remaps,
    "desubroutinize": True,
    "hinting": False,
    "globalSubrs": gsubr_count,
    "codepoints": len(coverage),
    "glyphs": len(font.getGlyphOrder()),
    "missingChars": missing,
    "fontBytes": OUT_FONT.stat().st_size,
    "path": "/common/nine-text.otf",
}
(ROOT / "reports" / "stop1" / "text-font.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
