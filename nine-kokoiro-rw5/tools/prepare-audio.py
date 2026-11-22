"""Transcode Title BGM and OP Song to 36 kbps Opus for 9-nine- RW5 (menus uniformly use Title BGM)."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
FFMPEG = Path(r"D:\codex\2026-09-06\g\work\libs\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")
BGM_DIR = ROOT / "probe" / "extracted" / "data" / "bgm"
OP_MPG = ROOT / "probe" / "extracted" / "video" / "nine_OP.mpg"
DEST = ROOT / "src" / "common"
DEST.mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)

# Remove legacy menu-bgm.opus so all menus uniformly use Title BGM
legacy_menu = DEST / "menu-bgm.opus"
if legacy_menu.exists():
    legacy_menu.unlink()

TRACKS = [
    {
        "id": "title-bgm",
        "title": "Drowsy Morning (Title & Menu BGM)",
        "archiveSource": "data.xp3 (bgm/bgm01.ogg)",
        "src": BGM_DIR / "bgm01.ogg",
        "dst": DEST / "title-bgm.opus",
        "bitrate": "36k",
    },
    {
        "id": "opening-bgm",
        "title": "ReAliZe (OP Movie Track)",
        "archiveSource": "video.xp3#8 (nine_OP.mpg)",
        "src": OP_MPG,
        "dst": DEST / "opening-bgm.opus",
        "bitrate": "36k",
        "match_title_loudness": True,
    },
]


def probe_duration_ms(path: Path) -> int:
    res = subprocess.run([str(FFMPEG), "-i", str(path)], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not m:
        return 0
    return round((int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))) * 1000)


def measure_loudness(path: Path, pre_af: str | None = None) -> dict:
    cmd = [str(FFMPEG), "-i", str(path), "-vn", "-af"]
    af = f"{pre_af},volumedetect,loudnorm=print_format=json" if pre_af else "volumedetect,loudnorm=print_format=json"
    cmd.extend([af, "-f", "null", "-"])
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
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
    if tr.get("match_title_loudness"):
        # Lift quiet piano intro (+8 dB makeup above -26 dB) and match title BGM (-11.0 LUFS) without clipping.
        comp = "acompressor=threshold=-26dB:ratio=4:attack=10:release=250:makeup=8dB"
        pass1 = subprocess.run(
            [str(FFMPEG), "-i", str(tr["src"]), "-vn", "-af", f"{comp},loudnorm=I=-11.5:TP=-1.2:LRA=3.5:print_format=json", "-f", "null", "-"],
            capture_output=True,
            text=True,
            check=True,
        )
        s = json.loads(re.search(r"\{\s*\"input_i\"[\s\S]*?\}", pass1.stderr).group(0))
        ln2 = (
            f"loudnorm=I=-11.5:TP=-1.2:LRA=3.5:measured_I={s['input_i']}:measured_TP={s['input_tp']}"
            f":measured_LRA={s['input_lra']}:measured_thresh={s['input_thresh']}:offset={s['target_offset']}:linear=false"
        )
        af_args = ["-af", f"{comp},{ln2},alimiter=limit=-1.0dB"]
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

out = {
    "tracks": report,
    "totalBytes": sum(r["bytes"] for r in report),
}
(ROOT / "reports" / "stop1" / "audio.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps(out, ensure_ascii=False, indent=2))
