"""Inspect 9-nine- decompiled patch vs data SCN scripts, choices, nexts, chapter names, and asset requests."""
import collections
import json
from pathlib import Path

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
PATCH_DIR = ROOT / "probe" / "patch_scn_decoded"
DATA_DIR = ROOT / "probe" / "data_scn_decoded"
DEC_TXT = ROOT / "probe" / "decoded_text"

# 1. Inspect scenario/start.ks, scnsel.ks, maplist.ks, main/scenelist.csv, main/scenetitle.csv
for rel in [
    "data/scenario/!scnlist.txt",
    "data/scenario/start.ks",
    "data/scenario/scnsel.ks",
    "data/main/scenelist.csv",
    "data/main/scenetitle.csv",
    "data/main/cglist.csv",
    "data/main/cgtitle.csv",
    "data/main/sdcglist.csv",
    "data/main/movielist.csv",
    "data/main/omakelist.csv",
    "data/main/charlist.csv",
    "data/main/imagemulti.txt",
    "data/main/imagenamemap.txt",
    "data/main/bgmtitlemap.csv",
    "data/main/soundlist.csv",
    "data/fgimage/emotion.txt",
    "data/fgimage/facezoom.csv",
]:
    p = DEC_TXT / rel
    if p.exists():
        txt = p.read_text(encoding="utf-8", errors="replace")
        print(f"=== {rel} ({len(txt)} chars) ===")
        print(txt[:1000])
        if len(txt) > 1000:
            print("... [TRUNCATED]")

# 2. Check all 17 patch vs data scenes in detail
print("\n=== ALL 17 PATCH SCN OVERVIEW ===")
for i in range(1, 18):
    fn = f"a{i:02d}.txt.json"
    p = json.loads((PATCH_DIR / fn).read_text(encoding="utf-8"))
    d = json.loads((DATA_DIR / fn).read_text(encoding="utf-8"))
    print(f"\n[{fn}] name={p.get('name')} scenes={len(p['scenes'])}")
    for idx, (ps, ds) in enumerate(zip(p["scenes"], d["scenes"])):
        pt = ps.get("texts") or []
        dt = ds.get("texts") or []
        # Check if any text line is empty or still Japanese when data had text
        print(
            f"  #{idx:02d} label={ps.get('label')} title={ps.get('title')!r} "
            f"texts={len(pt)}/{len(dt)} selects={len(ps.get('selects') or [])} "
            f"nexts={ps.get('nexts')}"
        )
        if ps.get("selects"):
            print(f"       SELECTS: {ps['selects']}")
        if idx == 0 and pt:
            print(f"       SAMPLE_T0_PATCH: {pt[0]}")
            print(f"       SAMPLE_T0_DATA : {dt[0]}")
            if len(pt) > 2:
                print(f"       SAMPLE_T2_PATCH: {pt[2]}")
                print(f"       SAMPLE_T2_DATA : {dt[2]}")
