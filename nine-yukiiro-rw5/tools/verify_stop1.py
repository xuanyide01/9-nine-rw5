"""Verify all Stop 1 deliverables: coverage, graph, chunks, images, atlases, UI, OP, audio, font, and budget."""
import json
from pathlib import Path
from PIL import Image
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
COMMON = ROOT / "src" / "common"
EP = json.loads((ROOT / "episode.json").read_text("utf-8"))

# 1. Coverage & graph & story chunks
cov = json.loads((ROOT / "reports" / "stop1" / "coverage_report.json").read_text("utf-8"))
assert cov["origScenesTotal"] == cov["patchScenesTotal"] and cov["origScenesTotal"] > 0
assert cov["missingCnTotal"] == 0, f"Missing CN lines: {cov['missingCnTotal']}"

graph = json.loads((ROOT / "converted" / "graph.json").read_text("utf-8"))
assert len(graph["nodes"]) > 0
assert len(graph["chapters"]) == len(EP["chapters"])
assert (COMMON / "graph.js").exists()

story_files = sorted((COMMON / "story").rglob("*.txt"))
assert story_files
max_chunk_bytes = max(p.stat().st_size for p in story_files)
assert max_chunk_bytes <= 28672, f"Chunk exceeds 28 KiB: {max_chunk_bytes}"

graph_js_txt = (COMMON / "graph.js").read_text("utf-8")
prefix = "export const GRAPH = "
assert graph_js_txt.startswith(prefix)
graph_rt = json.loads(graph_js_txt[len(prefix):].rstrip(";\r\n"))

for nid in graph["nodes"]:
    raw = json.loads((ROOT / "converted" / f"{nid}.json").read_text("utf-8"))
    rt_chunks = graph_rt["nodes"][nid].get("chunks", [])
    assert sum(c["count"] for c in rt_chunks) == len(raw), (nid, len(raw), rt_chunks)
    for c in rt_chunks:
        assert (COMMON / "story" / c["file"]).exists(), c["file"]

# 2. Image map & unresolved check
failures = json.loads((ROOT / "reports" / "stop1" / "image-failures.json").read_text("utf-8"))
assert len(failures) == 0, failures
reqs = json.loads((ROOT / "converted" / "image-requests.json").read_text("utf-8"))
imap = json.loads((ROOT / "converted" / "image-map.json").read_text("utf-8"))
assert len(imap) == len(reqs)

checked_imgs = set()
for aid, v in imap.items():
    for key in ("src", "patch"):
        rel = v.get(key)
        if not rel or rel in checked_imgs:
            continue
        checked_imgs.add(rel)
        p = ROOT / "src" / rel.lstrip("/")
        assert p.exists(), p
        with Image.open(p) as im:
            im.load()
            assert im.width <= 432 and im.height <= 286, (rel, im.size)

# Verify gallery images exist and decode cleanly
gallery = json.loads((COMMON / "gallery.txt").read_text("utf-8"))
assert len(gallery) > 0
gal_variants = 0
for grp in gallery:
    for rel in grp["variants"]:
        gal_variants += 1
        p = ROOT / "src" / rel.lstrip("/")
        assert p.exists(), p
        if rel not in checked_imgs:
            checked_imgs.add(rel)
            with Image.open(p) as im:
                im.load()
                assert im.width <= 432 and im.height <= 286, (rel, im.size)

# 3. Logo & UI assets
logo = Image.open(COMMON / "logo.png")
assert logo.size == (192, 192) and logo.mode == "RGBA"
assert all(logo.getpixel(pt)[3] == 0 for pt in [(0, 0), (191, 0), (0, 191), (191, 191)])

for p in (COMMON / "ui").iterdir():
    if p.is_file():
        with Image.open(p) as im:
            im.load()
            max_h = 514 if p.name.startswith("title-bg") else 286
            assert im.width <= 432 and im.height <= max_h, (p.name, im.size)

# 4. OP frames & timeline
tl = json.loads((ROOT / "converted" / "opening" / "timeline.json").read_text("utf-8"))
assert tl["frameCount"] == len(tl["frames"]) >= 400
for fr in tl["frames"]:
    fp = ROOT / "src" / fr["src"].lstrip("/")
    assert fp.exists(), fp
with Image.open(ROOT / "src" / tl["frames"][0]["src"].lstrip("/")) as im:
    assert im.size == (tl["width"], tl["height"]) and im.width <= 432 and im.height <= 243

# 5. Audio tracks
audio_rep = json.loads((ROOT / "reports" / "stop1" / "audio.json").read_text("utf-8"))
assert len(audio_rep["tracks"]) == 2
for tr in audio_rep["tracks"]:
    fp = ROOT / "src" / tr["path"].lstrip("/")
    assert fp.exists() and fp.stat().st_size == tr["bytes"]
    assert fp.read_bytes()[:4] == b"OggS"

# 6. Font subset coverage & desubroutinize check
font_p = COMMON / "nine-text.otf"
tt = TTFont(font_p)
cmap = set(tt.getBestCmap())
font_rep = json.loads((ROOT / "reports" / "stop1" / "text-font.json").read_text("utf-8"))
assert font_rep["desubroutinize"] is True and font_rep["hinting"] is False
assert font_rep["globalSubrs"] == 0
assert len(font_rep["missingChars"]) == 0

checked_strings = 0


def check_obj(obj):
    global checked_strings
    if isinstance(obj, str):
        checked_strings += 1
        for ch in obj:
            if not ch.isspace() and ord(ch) >= 32 and ch != "\ufeff":
                assert ord(ch) in cmap, f"Missing glyph {ch!r} (U+{ord(ch):04X})"
    elif isinstance(obj, list):
        for x in obj:
            check_obj(x)
    elif isinstance(obj, dict):
        for x in obj.values():
            check_obj(x)


for sf in story_files:
    check_obj(json.loads(sf.read_text("utf-8")))
check_obj(gallery)
check_obj(graph["endings"])
check_obj(graph["chapters"])

# 7. Budget bounds (< 10 MB strict package ceiling)
budget = json.loads((ROOT / "reports" / "stop1" / "budget.json").read_text("utf-8"))
assert budget["projectedTotal"]["zipBytes"] < 10000000, f"Projected RPK >= 10MB: {budget['projectedTotal']['zipBytes']}"
assert budget["projectedTotal"]["entries"] <= 4100

summary = {
    "status": "PASS",
    "episode": EP["key"],
    "scripts": cov["scriptsTotal"],
    "nodes": len(graph["nodes"]),
    "storyChunks": len(story_files),
    "maxChunkBytes": max_chunk_bytes,
    "imageMapCount": len(imap),
    "galleryGroups": len(gallery),
    "galleryVariants": gal_variants,
    "checkedImageFiles": len(checked_imgs),
    "opFrames": tl["frameCount"],
    "audioTracks": len(audio_rep["tracks"]),
    "fontGlyphs": font_rep["glyphs"],
    "fontStringsVerified": checked_strings,
    "stop1ZipBytes": budget["stop1Measured"]["zipBytes"],
    "stop1Entries": budget["stop1Measured"]["entries"],
    "projectedZipBytes": budget["projectedTotal"]["zipBytes"],
    "projectedEntries": budget["projectedTotal"]["entries"],
    "estimatedPeakRamBytes": budget["runtimeRamEstimate"]["estimatedPeakAssetHeapBytes"],
}
(ROOT / "reports" / "stop1" / "verification.json").write_text(json.dumps(summary, indent=2), "utf-8")
print(json.dumps(summary, indent=2))
