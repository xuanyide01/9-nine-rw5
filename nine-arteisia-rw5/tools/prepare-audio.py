"""Transcode Title BGM (bgm24.ogg) and OP Song (video/op.wmv) to 36 kbps Opus for as:9-nine- ARTEISIA RW5."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FFMPEG = Path(r"D:\codex\2026-09-06\g\work\libs\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")
BGM_DIR = ROOT / "probe" / "extracted" / "data" / "bgm"
OP_WMV = ROOT / "probe" / "extracted" / "data" / "video" / "op.wmv"
DEST = ROOT / "src" / "common"
DEST.mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)

TRACKS = [
    {
        "id": "title-bgm",
        "title": "Title BGM (bgm24)",
        "archiveSource": "data.xp3 (bgm/bgm24.ogg)",
        "src": BGM_DIR / "bgm24.ogg",
        "dst": DEST / "title-bgm.opus",
        "bitrate": "36k",
        "normalize": False,
    },
    {
        "id": "opening-bgm",
        "title": "OP Movie Track (video/op.wmv)",
        "archiveSource": "data.xp3 (video/op.wmv)",
        "src": OP_WMV,
        "dst": DEST / "opening-bgm.opus",
        "bitrate": "36k",
        "normalize": True,
    },
]


def probe_duration_ms(path: Path) -> int:
    res = subprocess.run([str(FFMPEG), "-i", str(path)], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not m:
        return 0
    return round((int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))) * 1000)


def measure_loudness(path: Path) -> dict:
    res = subprocess.run(
        [str(FFMPEG), "-i", str(path), "-vn", "-af", "volumedetect,loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    mv = re.search(r"mean_volume:\s*([-\d.]+)", res.stderr)
    xv = re.search(r"max_volume:\s*([-\d.]+)", res.stderr)
    ln = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", res.stderr)
    stats = json.loads(ln.group(0)) if ln else {}
    stats["mean_db"] = float(mv.group(1)) if mv else None
    stats["max_db"] = float(xv.group(1)) if xv else None
    return stats


report = []
for tr in TRACKS:
    af_args = []
    if tr.get("normalize"):
        pass1 = subprocess.run(
            [str(FFMPEG), "-i", str(tr["src"]), "-vn", "-af", "loudnorm=I=-11.5:TP=-1.2:LRA=5.0:print_format=json", "-f", "null", "-"],
            capture_output=True,
            text=True,
            check=True,
        )
        s = json.loads(re.search(r"\{\s*\"input_i\"[\s\S]*?\}", pass1.stderr).group(0))
        ln2 = (
            f"loudnorm=I=-11.5:TP=-1.2:LRA=5.0:measured_I={s['input_i']}:measured_TP={s['input_tp']}"
            f":measured_LRA={s['input_lra']}:measured_thresh={s['input_thresh']}:offset={s['target_offset']}:linear=false"
        )
        af_args = ["-af", f"{ln2},alimiter=limit=-1.0dB"]
    subprocess.run(
        [
            str(FFMPEG),
            "-y",
            "-i",
            str(tr["src"]),
            "-vn",
            *af_args,
            "-c:a",
            "libopus",
            "-b:a",
            tr["bitrate"],
            "-vbr",
            "on",
            "-compression_level",
            "10",
            "-application",
            "audio",
            str(tr["dst"]),
        ],
        check=True,
        capture_output=True,
    )
    dur_ms = probe_duration_ms(tr["dst"])
    sz = tr["dst"].stat().st_size
    loud = measure_loudness(tr["dst"])
    report.append({
        "id": tr["id"],
        "title": tr["title"],
        "archiveSource": tr["archiveSource"],
        "path": "/common/" + tr["dst"].name,
        "bitrate": tr["bitrate"],
        "durationMs": dur_ms,
        "sourceBytes": tr["src"].stat().st_size,
        "bytes": sz,
        "meanDb": loud.get("mean_db"),
        "maxDb": loud.get("max_db"),
        "lufs": float(loud["input_i"]) if loud.get("input_i") else None,
    })

(ROOT / "reports" / "stop1" / "audio.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")

# Sync TRACKS durations in src/common/title-music.js
tm_path = DEST / "title-music.js"
tm_txt = tm_path.read_text("utf-8")
by_id = {r["id"]: r for r in report}
t_ms = by_id["title-bgm"]["durationMs"]
o_ms = by_id["opening-bgm"]["durationMs"]
tm_txt = re.sub(
    r"export const TRACKS = \{[\s\S]*?\};",
    "export const TRACKS = {\n"
    f"  title: {{ src: '/common/title-bgm.opus', contentMs: {max(1000, t_ms - 800)}, durationSec: {t_ms / 1000:.2f} }},\n"
    f"  opening: {{ src: '/common/opening-bgm.opus', contentMs: {max(1000, o_ms - 800)}, durationSec: {o_ms / 1000:.2f} }},\n"
    "};",
    tm_txt,
)
tm_path.write_text(tm_txt, "utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
