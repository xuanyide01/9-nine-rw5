"""Compute exact Stop 1 byte, entry, and runtime RAM budget table for 9-nine- RW5."""
import io
import json
import zipfile
from pathlib import Path

ROOT = Path(r"E:\Antigravity\nine-yukiiro-rw5")
COMMON = ROOT / "src" / "common"
OUT_DIR = ROOT / "reports" / "stop1"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CATEGORIES = [
    ("images_static", "Images: BG / EV CG / SD CG (JPEG q80, <=432x286)", lambda p: p.relative_to(COMMON).parts[0] == "images" and p.suffix.lower() == ".jpg"),
    ("images_portraits", "Images: Portrait Bodies (256-color PNG)", lambda p: p.relative_to(COMMON).parts[0] == "images" and p.suffix.lower() == ".png"),
    ("images_faces", "Images: Portrait Expression Atlases (256x256 256-color PNG)", lambda p: p.relative_to(COMMON).parts[0] == "faces"),
    ("images_ui", "Images: 9-nine- HD UI Assets & 192x192 App Icon", lambda p: p.relative_to(COMMON).parts[0] == "ui" or p.name == "logo.png"),
    ("opening_frames", "Images: OP Video Frames (384x216 JPEG q70 @ 6fps)", lambda p: p.relative_to(COMMON).parts[0] == "opening"),
    ("audio", "Audio: Unified Title/Menu + OP (36 kbps Opus)", lambda p: p.suffix.lower() == ".opus"),
    ("story_chunks", "Text/Data: Story Chunks (<=20 KiB UTF-8 JSON)", lambda p: p.relative_to(COMMON).parts[0] == "story"),
    ("text_other", "Text/Font/Meta: graph.js + gallery.txt + subset OTF", lambda p: p.suffix.lower() in (".js", ".txt", ".otf") and p.relative_to(COMMON).parts[0] != "story"),
]

all_files = sorted(p for p in COMMON.rglob("*") if p.is_file())
classified = set()
rows = []


def zip_size_of(files: list[Path]) -> int:
    if not files:
        return 0
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in files:
            rel = "common/" + f.relative_to(COMMON).as_posix()
            zf.write(f, rel)
    return len(buf.getvalue())


for key, label, pred in CATEGORIES:
    matched = [p for p in all_files if p not in classified and pred(p)]
    classified.update(matched)
    rows.append({
        "key": key,
        "label": label,
        "entries": len(matched),
        "rawBytes": sum(p.stat().st_size for p in matched),
        "zipBytes": zip_size_of(matched),
    })

unclassified = [p for p in all_files if p not in classified]
if unclassified:
    rows.append({
        "key": "other",
        "label": "Other",
        "entries": len(unclassified),
        "rawBytes": sum(p.stat().st_size for p in unclassified),
        "zipBytes": zip_size_of(unclassified),
    })

total_entries = sum(r["entries"] for r in rows)
total_raw = sum(r["rawBytes"] for r in rows)
total_zip = zip_size_of(all_files)


def group_sum(keys):
    sub = [r for r in rows if r["key"] in keys]
    return {
        "entries": sum(r["entries"] for r in sub),
        "rawBytes": sum(r["rawBytes"] for r in sub),
        "zipBytes": sum(r["zipBytes"] for r in sub),
    }


groups = {
    "imagesTotal": group_sum({"images_static", "images_portraits", "images_faces", "images_ui", "opening_frames"}),
    "audioTotal": group_sum({"audio"}),
    "textFontOtherTotal": group_sum({"story_chunks", "text_other", "other"}),
}

APP_CODE_EST = {"entries": 20, "zipBytes": 120000}
LIMIT_BYTES = 10000000
LIMIT_ENTRIES = 4100

# Peak Runtime Memory Estimate (for 10 MB RAM ceiling on REDMI Watch 5)
# Worst-case reading scene: 1 BG (432x243x4 = 419 KB) + 3 portraits (~200x243x4x3 = 583 KB)
# + 3 face atlases (256x256x4x3 = 786 KB) + font (~480 KB) + graph.js (~15 KB) + 1 chunk (~20 KB -> ~80 KB JS obj)
ram_estimate = {
    "ramCeilingBytes": 10 * 1024 * 1024,
    "bgFramebufferBytes": 432 * 243 * 4,
    "titleBgFramebufferBytes": 432 * 514 * 4,
    "max3PortraitsBytes": 3 * 220 * 243 * 4,
    "max3AtlasesBytes": 3 * 256 * 256 * 4,
    "opSingleFrameBytes": 384 * 216 * 4,
    "fontWorkingBytes": (COMMON / "nine-text.otf").stat().st_size if (COMMON / "nine-text.otf").exists() else 0,
    "graphAndChunkHeapEstBytes": 350000,
    "estimatedPeakAssetHeapBytes": (432 * 243 * 4) + (3 * 220 * 243 * 4) + (3 * 256 * 256 * 4) + 500000 + 350000,
}

budget = {
    "limits": {"maxPackageBytes": LIMIT_BYTES, "maxEntries": LIMIT_ENTRIES, "maxRuntimeRamBytes": 10 * 1024 * 1024},
    "stop1Measured": {"entries": total_entries, "rawBytes": total_raw, "zipBytes": total_zip},
    "groups": groups,
    "breakdown": rows,
    "appCodeEstimate": APP_CODE_EST,
    "projectedTotal": {
        "entries": total_entries + APP_CODE_EST["entries"],
        "zipBytes": total_zip + APP_CODE_EST["zipBytes"],
        "remainingZipBytes": LIMIT_BYTES - total_zip - APP_CODE_EST["zipBytes"],
        "remainingEntries": LIMIT_ENTRIES - total_entries - APP_CODE_EST["entries"],
    },
    "runtimeRamEstimate": ram_estimate,
}

(OUT_DIR / "budget.json").write_text(json.dumps(budget, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps(budget, ensure_ascii=False, indent=2))
