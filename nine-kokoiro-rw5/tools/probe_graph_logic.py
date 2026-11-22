"""Inspect all branching flags, variables, chapter titles, movies, and endings in 9-nine-."""
import json
from pathlib import Path

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
PATCH_DIR = ROOT / "probe" / "patch_scn_decoded"
DEC_TXT = ROOT / "probe" / "decoded_text"

# 1. Inspect custom.ks, sysmenu.ks, default.tjs, envinit.tjs, omakemode.ks, moviemode.ks for flags & flow
for rel in [
    "data/main/custom.ks",
    "data/scenario/moviemode.ks",
    "data/scenario/macro.ks",
    "data/main/default.tjs",
    "data/main/bgmtitleindicator.tjs",
]:
    p = DEC_TXT / rel
    if p.exists():
        txt = p.read_text(encoding="utf-8", errors="replace")
        print(f"=== {rel} ({len(txt)} chars) ===")
        for line in txt.splitlines():
            low = line.lower()
            if any(k in low for k in ["loop_my", "bad_route", "likable", "select_my", "allclear", "clear", "movie", "nine_op", "nine_ed", "bgm", "title", "xrated", "adult", "chapter", "a01", "a10", "a17"]):
                print(" ", line[:160])

# 2. Inspect ALL scenes' nexts, selects, and special lines (type != text) across a01..a17
print("\n=== GRAPH EDGES & SPECIAL LINES ===")
for i in range(1, 18):
    d = json.loads((PATCH_DIR / f"a{i:02d}.txt.json").read_text(encoding="utf-8"))
    for sc in d["scenes"]:
        lbl = sc["label"]
        nx = sc.get("nexts")
        sel = sc.get("selects")
        if sel or (nx and (len(nx) > 1 or any(x.get("eval") or x.get("storage") != d["name"] for x in nx))):
            print(f"{d['name']} {lbl}: nexts={nx} selects={[(s.get('exp'), s.get('storage'), s.get('target'), s.get('language')[2]['text']) for s in (sel or [])]}")
        # Also check lines for tag/eval/movie/etc.
        for li, ln in enumerate(sc.get("lines") or []):
            if isinstance(ln, dict):
                s = json.dumps(ln, ensure_ascii=False)
                if any(k in s for k in ["loop_my", "bad_route", "likable", "select_my", "movie", "allclear", "clear", "OP", "ED"]):
                    print(f"  line[{li}] {d['name']} {lbl}: {s[:220]}")
            elif isinstance(ln, list) and len(ln) >= 2:
                s = json.dumps(ln, ensure_ascii=False)
                if any(k in s for k in ["loop_my", "bad_route", "likable", "select_my", "movie", "allclear", "clear", "nine_OP", "nine_ED"]):
                    print(f"  line[{li}] {d['name']} {lbl}: {s[:220]}")
