"""Extract 9-nine- OP (video.xp3#8 nine_OP.mpg) into 5 fps 224x126 watch JPEG frames + timeline."""
import json
import re
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(r"E:\Antigravity\nine-haruiro-rw5")
FFMPEG = Path(r"D:\codex\2026-09-06\g\work\libs\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")
OP_MPG = ROOT / "probe" / "extracted" / "video" / "nine_OP.mpg"

RAW_DIR = ROOT / "probe" / "opening_raw"
DEST_DIR = ROOT / "src" / "common" / "opening"
CONV_DIR = ROOT / "converted" / "opening"
RAW_DIR.mkdir(parents=True, exist_ok=True)
DEST_DIR.mkdir(parents=True, exist_ok=True)
CONV_DIR.mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)

for old in RAW_DIR.glob("*.png"):
    old.unlink()
for old in DEST_DIR.rglob("*"):
    if old.is_file():
        old.unlink()

import os

FPS = int(os.environ.get("NINE_OP_FPS", "6"))
WIDTH = int(os.environ.get("NINE_OP_WIDTH", "384"))
HEIGHT = int(os.environ.get("NINE_OP_HEIGHT", "216"))
JPEG_QUALITY = int(os.environ.get("NINE_OP_QUALITY", "70"))

probe = subprocess.run([str(FFMPEG), "-i", str(OP_MPG)], capture_output=True, text=True)
m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", probe.stderr)
duration_s = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 99.91
duration_ms = round(duration_s * 1000)

subprocess.run(
    [
        str(FFMPEG),
        "-y",
        "-i",
        str(OP_MPG),
        "-vf",
        f"fps={FPS},scale={WIDTH}:{HEIGHT}:flags=lanczos",
        str(RAW_DIR / "f_%04d.png"),
    ],
    check=True,
    capture_output=True,
)

raw_frames = sorted(RAW_DIR.glob("f_*.png"))
total_bytes = 0
timeline_frames = []

for i, fp in enumerate(raw_frames):
    rel = f"{i // 48:02d}/{i % 48:02d}.jpg"
    out_p = DEST_DIR / rel
    out_p.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(fp).convert("RGB")
    im.save(out_p, format="JPEG", optimize=True, quality=JPEG_QUALITY, subsampling=2)
    sz = out_p.stat().st_size
    total_bytes += sz
    timeline_frames.append({
        "index": i,
        "atMs": round(i * 1000 / FPS),
        "src": "/common/opening/" + rel,
        "bytes": sz,
    })

timeline = {
    "sourceArchive": "video.xp3#8 (nine_OP.mpg)",
    "fps": FPS,
    "width": WIDTH,
    "height": HEIGHT,
    "durationMs": duration_ms,
    "frameCount": len(timeline_frames),
    "totalBytes": total_bytes,
    "jpegQuality": JPEG_QUALITY,
    "frames": timeline_frames,
}
(CONV_DIR / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), "utf-8")
(ROOT / "reports" / "stop1" / "opening.json").write_text(
    json.dumps({k: v for k, v in timeline.items() if k != "frames"}, ensure_ascii=False, indent=2),
    "utf-8",
)
print(json.dumps({k: v for k, v in timeline.items() if k != "frames"}, ensure_ascii=False, indent=2))

# Auto-sync src/common/opening.js timing constants to exact video duration & FPS
op_js = (
    f"// 9-nine- OP movie timeline ({WIDTH}x{HEIGHT} JPEG q{JPEG_QUALITY} @ {FPS}fps, {len(timeline_frames)} frames).\n"
    f"export const OPENING_DURATION = {duration_ms};\n"
    f"export const OPENING_FRAMES = {len(timeline_frames)};\n"
    f"export const OPENING_FPS = {FPS};\n"
    + (ROOT / "src" / "common" / "opening.js").read_text("utf-8").split("export const OPENING_FPS", 1)[1].split("\n", 1)[1]
)
(ROOT / "src" / "common" / "opening.js").write_text(op_js, "utf-8")
