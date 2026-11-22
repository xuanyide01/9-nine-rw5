"""Shelf-pack portrait expression patches into 256x256 palette atlases (2px gutters, grouped by character)."""
import json
import os
from pathlib import Path
from PIL import Image

ROOT = Path(r"E:\Antigravity\nine-sorairo-rw5")
SOURCE = ROOT / "src" / "common" / "images"
DEST = ROOT / "src" / "common" / "faces"
DEST.mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)

mpath = ROOT / "converted" / "image-map.json"
backup = ROOT / "reports" / "stop1" / "image-map-before-atlas.json"
if backup.exists():
    raise RuntimeError("Expression atlases already packed; re-run prepare-images.py before re-packing.")

m = json.loads(mpath.read_text("utf-8"))
backup.write_text(json.dumps(m, ensure_ascii=False, separators=(",", ":")), "utf-8")

for old in DEST.rglob("*"):
    if old.is_file():
        old.unlink()

# 256-color character-grouped 256x256 atlases maximize sharpness within 10 MB total RPK cap
ATLAS_COLORS = int(os.environ.get("NINE_ATLAS_COLORS", "256"))
ATLAS_SIZE = 256
PAD = 2

patch_char = {}
for v in m.values():
    if v.get("patch"):
        patch_char.setdefault(v["patch"], v["original"]["file"])

patch_items = []
for src in sorted(patch_char.keys(), key=lambda s: (patch_char[s], s)):
    p = ROOT / "src" / src.lstrip("/")
    with Image.open(p) as im:
        assert im.width <= ATLAS_SIZE and im.height <= ATLAS_SIZE, (src, im.size)
        patch_items.append((src, im.width, im.height, p.stat().st_size))

sheets = []
cur_items = []
x = y = row_h = 0

for src, w, h, _ in patch_items:
    if x > 0 and x + w > ATLAS_SIZE:
        x = 0
        y += row_h + PAD
        row_h = 0
    if y + h > ATLAS_SIZE:
        sheets.append(cur_items)
        cur_items = []
        x = y = row_h = 0
    cur_items.append((src, x, y, w, h))
    x += w + PAD
    row_h = max(row_h, h)

if cur_items:
    sheets.append(cur_items)

translation = {}
before_bytes = sum(x[3] for x in patch_items)
after_bytes = 0

for atlas_idx, items in enumerate(sheets):
    canvas = Image.new("RGBA", (ATLAS_SIZE, ATLAS_SIZE))
    rel = f"{atlas_idx // 48:02d}/{atlas_idx % 48:02d}.png"
    for src, px, py, pw, ph in items:
        p = ROOT / "src" / src.lstrip("/")
        im = Image.open(p).convert("RGBA")
        canvas.paste(im, (px, py))
        translation[src] = {
            "atlas": "/common/faces/" + rel,
            "rect": [px, py, pw, ph],
        }
    out_p = DEST / rel
    out_p.parent.mkdir(parents=True, exist_ok=True)
    if ATLAS_COLORS > 0:
        canvas.quantize(colors=ATLAS_COLORS, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
            out_p, format="PNG", optimize=True, compress_level=9
        )
    else:
        canvas.save(out_p, format="PNG", optimize=True, compress_level=9)
    after_bytes += out_p.stat().st_size

for v in m.values():
    if v.get("patch"):
        t = translation[v["patch"]]
        v["patch"] = t["atlas"]
        v["patchAtlas"] = [ATLAS_SIZE, ATLAS_SIZE, t["rect"][0], t["rect"][1]]

mpath.write_text(json.dumps(m, ensure_ascii=False, separators=(",", ":")), "utf-8")

main_srcs = {v["src"] for v in m.values()}
removed = 0
for src in patch_char:
    if src in main_srcs:
        continue
    p = (ROOT / "src" / src.lstrip("/")).resolve()
    assert p.is_relative_to(SOURCE.resolve())
    if p.exists():
        p.unlink()
        removed += 1

main_bytes = sum(p.stat().st_size for p in SOURCE.rglob("*") if p.is_file())
report = {
    "expressions": len(patch_char),
    "atlases": len(sheets),
    "paletteColors": ATLAS_COLORS,
    "atlasSize": [ATLAS_SIZE, ATLAS_SIZE],
    "gutterPx": PAD,
    "beforePatchBytes": before_bytes,
    "afterAtlasBytes": after_bytes,
    "removedRawPatches": removed,
    "remainingMainImageFiles": sum(1 for p in SOURCE.rglob("*") if p.is_file()),
    "remainingMainImageBytes": main_bytes,
    "totalImagesAndFacesBytes": main_bytes + after_bytes,
}
(ROOT / "reports" / "stop1" / "expression-atlases.json").write_text(json.dumps(report, indent=2), "utf-8")
print(json.dumps(report, indent=2))
