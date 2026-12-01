"""Audit the signed lightweight 9-nine- Watch 5 RPK (< 4 MB, zero audio, zero OP) against all rules."""
import io
import json
import re
import zipfile
from pathlib import Path
from PIL import Image
from fontTools.ttLib import TTFont
from rpk_signature import audit

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "src/manifest.json").read_text("utf-8"))
pkg_path = ROOT / "dist" / f"{manifest['package']}.debug.{manifest['versionName']}.rpk"

report = audit(pkg_path)
assert report["bytes"] < 4000000, f"Package exceeds 4 MB cap: {report['bytes']}"
assert report["entries"] <= 4100, f"Too many ZIP entries: {report['entries']}"

z = zipfile.ZipFile(pkg_path)
assert json.loads(z.read("manifest-watch.json")) == manifest
assert manifest["package"] == "com.antigravity.nine_arteisia_lite.rw5"
assert manifest["name"] == "9-nine- ARTEISIA 轻量版"
features = [f.get("name") for f in manifest.get("features", [])]
assert "system.audio" not in features, f"system.audio must be removed in lite edition: {features}"

images = 0
max_chunk_bytes = 0
story_chunks = 0
audio_files = []
op_files = []
forbidden = []

for name in z.namelist():
    if name.endswith("/"):
        continue
    low = name.lower()
    if any(tok in low for tok in ("adult", "voice", "r18", "hscene")):
        forbidden.append(name)
    if low.startswith("common/opening") or low == "common/title-music.js":
        op_files.append(name)
    if name.startswith("common/"):
        assert z.read(name) == (ROOT / "src" / name).read_bytes(), f"Modified during pack: {name}"
    if name.startswith("common/story/") and name.endswith(".txt"):
        story_chunks += 1
        sz = len(z.read(name))
        if sz > max_chunk_bytes:
            max_chunk_bytes = sz
        assert sz <= 28 * 1024, f"Story chunk exceeds 28 KiB: {name} ({sz} B)"
    if low.endswith((".opus", ".mp3", ".wav", ".ogg")):
        audio_files.append(name)
    if low.endswith((".png", ".jpg", ".jpeg")):
        im = Image.open(io.BytesIO(z.read(name)))
        im.load()
        images += 1
        if name.startswith("common/ui/title-bg"):
            assert im.size == (432, 514), (name, im.size)
        elif name.startswith("common/ui/"):
            assert im.width <= 432 and im.height <= 514, (name, im.size)
        elif name.startswith("common/faces/"):
            assert im.size == (256, 256), (name, im.size)
        elif name == "common/logo.png":
            assert im.size == (192, 192) and im.mode == "RGBA", (name, im.size, im.mode)
        else:
            assert im.width <= 432 and im.height <= 286, (name, im.size)

assert not forbidden, f"Forbidden adult/voice files found in RPK: {forbidden}"
assert not audio_files, f"Audio files must not exist in lite RPK: {audio_files}"
assert not op_files, f"OP files must not exist in lite RPK: {op_files}"

icon = Image.open(io.BytesIO(z.read("common/logo.png")))
assert icon.size == (192, 192) and icon.mode == "RGBA"
assert all(icon.getpixel(q)[3] == 0 for q in [(0, 0), (191, 0), (0, 191), (191, 191)])

font_bytes = z.read("common/nine-text.otf")
tt = TTFont(io.BytesIO(font_bytes))
global_subrs = len(tt["CFF "].cff.GlobalSubrs) if "CFF " in tt else 0
assert global_subrs == 0, f"Font globalSubrs must be 0, got {global_subrs}"
font_cmap = set(tt.getBestCmap())

strings = []


def visit(v):
    if isinstance(v, str):
        strings.append(v)
    elif isinstance(v, list):
        for x in v:
            visit(x)
    elif isinstance(v, dict):
        for x in v.values():
            visit(x)


for n in z.namelist():
    if n.startswith("common/") and n.endswith(".txt"):
        visit(json.loads(z.read(n)))

graph_raw = (ROOT / "src/common/graph.js").read_text("utf-8")
graph_obj = json.loads(graph_raw.split("export const GRAPH = ", 1)[1].rstrip(";\r\n "))
visit(graph_obj)

ux_src = (ROOT / "src/pages/index/index.ux").read_text("utf-8")
for m in re.findall(r">([^<>{}]+)<", ux_src.split("<script>")[0]):
    s = m.strip()
    if s:
        strings.append(s)
for m in re.findall(r"'([^'\\]{1,80})'", ux_src.split("<script>")[1].split("<style>")[0]):
    if any("\u4e00" <= c <= "\u9fff" for c in m):
        strings.append(m)

missing = sorted({c for s in strings for c in s if not (c.isspace() or ord(c) < 32 or ord(c) in font_cmap or c == "\ufeff")})
assert not missing, f"Missing font glyphs: {missing}"

gallery_rows = json.loads(z.read("common/gallery.txt"))
report.update(
    status="PASS",
    edition="lite",
    compiler="aiot-toolkit 1.1.0",
    commonFilesMatchSource=True,
    decodedImages=images,
    storyChunks=story_chunks,
    maxChunkBytes=max_chunk_bytes,
    audioTracks=audio_files,
    opFiles=op_files,
    fontBytes=len(font_bytes),
    fontGlobalSubrs=global_subrs,
    fontGlyphs=len(tt.getGlyphOrder()),
    fontCoverageStrings=len(strings),
    missingGlyphs=missing,
    circularIcon=True,
    galleryGroups=len(gallery_rows),
    galleryImages=sum(len(g["variants"]) for g in gallery_rows),
    forbiddenAdultOrVoiceFiles=forbidden,
    emulatorTested=False,
    physicalDeviceTested=False,
)
(ROOT / "reports/package-audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
