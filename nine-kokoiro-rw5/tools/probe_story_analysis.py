"""Analyze 9-nine- script graph, coverage, chapter names, and asset references."""
import collections
import json
from pathlib import Path

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
PATCH_DIR = ROOT / "probe" / "patch_scn_decoded"
DATA_DIR = ROOT / "probe" / "data_scn_decoded"
NAME_MAP = json.loads((ROOT / "reports" / "stop0" / "name-map.json").read_text(encoding="utf-8"))

# Build lookup tables from name-map.json
avail_files = {}
for arc, entries in NAME_MAP.items():
    for e in entries:
        if e.get("isGarbage") or not e.get("resolvedName"):
            continue
        rn = e["resolvedName"].replace("\\", "/").lower()
        avail_files.setdefault(rn, []).append((arc, e["index"], e["magic"], e["origSize"]))
        avail_files.setdefault(Path(rn).name, []).append((arc, e["index"], e["magic"], e["origSize"]))

# 1. Coverage check across all 17 scripts
coverage = []
for i in range(1, 18):
    fn = f"a{i:02d}.txt.json"
    p = json.loads((PATCH_DIR / fn).read_text(encoding="utf-8"))
    d = json.loads((DATA_DIR / fn).read_text(encoding="utf-8"))
    p_scenes = p["scenes"]
    d_scenes = d["scenes"]
    assert len(p_scenes) == len(d_scenes)
    missing_cn = 0
    same_as_jp = 0
    total_lines = 0
    for ps, ds in zip(p_scenes, d_scenes):
        for pt, dt in zip(ps.get("texts") or [], ds.get("texts") or []):
            total_lines += 1
            lang = pt[2]
            jp = lang[0][1] if len(lang) > 0 and lang[0] else ""
            cn = lang[2][1] if len(lang) > 2 and lang[2] else ""
            if not cn or not str(cn).strip():
                missing_cn += 1
            elif cn == jp:
                same_as_jp += 1
    coverage.append({
        "script": f"a{i:02d}.txt",
        "scenes": len(p_scenes),
        "texts": total_lines,
        "missingCn": missing_cn,
        "sameAsJp": same_as_jp,
    })

print("=== COVERAGE ===")
for c in coverage:
    print(c)
print("Total texts:", sum(c["texts"] for c in coverage), "Missing CN:", sum(c["missingCn"] for c in coverage))

# 2. Trace XRated=false reachability vs XRated=true scenes
scripts = {}
for i in range(1, 18):
    d = json.loads((PATCH_DIR / f"a{i:02d}.txt.json").read_text(encoding="utf-8"))
    scripts[d["name"].lower()] = d

by_key = {}
entry_label = {}
for sname, sdata in scripts.items():
    entry_label[sname] = sdata["scenes"][0]["label"].lower()
    for sc in sdata["scenes"]:
        by_key[(sname, sc["label"].lower())] = (sname, sc)

def next_targets(sc, sname, xrated=False):
    outs = []
    raw_nexts = sc.get("nexts") or []
    # Check if there is a checkAdult() conditional branch
    has_adult_branch = any("checkAdult()" in (n.get("eval") or "") for n in raw_nexts)
    for n in raw_nexts:
        ev = (n.get("eval") or "").strip()
        if has_adult_branch:
            if xrated and "checkAdult()" in ev:
                st = (n.get("storage") or sname).lower()
                tg = (n.get("target") or entry_label.get(st, "*start")).lower()
                outs.append((st, tg, ev))
            elif (not xrated) and ("checkAdult()" not in ev):
                st = (n.get("storage") or sname).lower()
                tg = (n.get("target") or entry_label.get(st, "*start")).lower()
                outs.append((st, tg, ev))
            continue
        st = (n.get("storage") or sname).lower()
        if st == "start.ks":
            outs.append(("@end", (n.get("target") or "").lower(), ev))
        else:
            tg = (n.get("target") or entry_label.get(st, "*start")).lower()
            outs.append((st, tg, ev))
    for sel in sc.get("selects") or []:
        st = (sel.get("storage") or sname).lower()
        tg = (sel.get("target") or entry_label.get(st, "*start")).lower()
        outs.append((st, tg, sel.get("exp") or ""))
    return outs

def reachable_set(xrated=False):
    vis = set()
    stack = [("a01.txt", entry_label["a01.txt"])]
    while stack:
        k = stack.pop()
        if k[0] == "@end" or k in vis:
            continue
        vis.add(k)
        sname, sc = by_key[k]
        for st, tg, _ in next_targets(sc, sname, xrated=xrated):
            if st != "@end":
                stack.append((st, tg))
    return vis

reach_non_r18 = reachable_set(False)
reach_r18 = reachable_set(True)
all_keys = set(by_key.keys())
only_r18 = sorted(reach_r18 - reach_non_r18)
unreachable_both = sorted(all_keys - reach_r18 - reach_non_r18)
print("\n=== REACHABILITY ===")
print("Total scenes:", len(all_keys))
print("XRated=false reachable:", len(reach_non_r18), "texts:", sum(len(by_key[k][1].get("texts") or []) for k in reach_non_r18))
print("XRated=true only scenes:", only_r18)
print("Unreachable in both:", unreachable_both)

# 3. Collect all image / bg / ev / stand / bgm / movie refs in XRated=false vs XRated=true-only
def collect_refs(keys):
    imgs = collections.Counter()
    stands = collections.Counter()
    bgms = collections.Counter()
    actions = collections.Counter()
    movies = collections.Counter()
    for k in keys:
        _, sc = by_key[k]
        for t in sc.get("texts") or []:
            env = t[5] if len(t) > 5 and isinstance(t[5], dict) else {}
            for item in env.get("data") or []:
                if not isinstance(item, list) or len(item) < 3:
                    continue
                lname, lcls, ldata = item[0], item[1], item[2]
                if not isinstance(ldata, dict):
                    continue
                if lcls == "bgm":
                    rep = ldata.get("replay") or {}
                    if rep.get("filename"):
                        bgms[rep["filename"].lower()] += 1
                rd = ldata.get("redraw")
                if isinstance(rd, dict) and isinstance(rd.get("imageFile"), dict):
                    imf = rd["imageFile"]
                    fn = (imf.get("file") or "").lower()
                    if lcls == "character" or fn.endswith(".stand"):
                        opts = imf.get("options") or {}
                        stands[(fn, opts.get("pose",""), opts.get("dress",""), opts.get("face",""), opts.get("add",""))] += 1
                    elif fn:
                        imgs[(lcls, fn)] += 1
                if lcls == "movie" or lname == "movie":
                    movies[str(ldata)] += 1
        for line in sc.get("lines") or []:
            if isinstance(line, dict):
                actions[str(list(line.keys()))] += 1
    return imgs, stands, bgms, movies

imgs0, stands0, bgms0, mov0 = collect_refs(reach_non_r18)
imgs1, stands1, bgms1, mov1 = collect_refs(only_r18)

print("\n=== XRated=false REFS ===")
print("Image file refs (unique):", len(imgs0))
missing_imgs0 = []
for (lcls, fn), cnt in sorted(imgs0.items()):
    # Check if fn or fn.png or fn.tlg exists in avail_files
    found = any((fn + ext) in avail_files for ext in ("", ".png", ".tlg", ".jpg"))
    if not found:
        missing_imgs0.append((lcls, fn, cnt))
    print(f"  [{lcls}] {fn}: {cnt} (found={found})")
print("Missing in XRated=false:", missing_imgs0)

print("\nStands (unique combos):", len(stands0))
print("Stand characters:", sorted(set(x[0] for x in stands0)))
print("BGMs:", dict(bgms0))
print("Movies in XRated=false:", dict(mov0))

print("\n=== XRated=true ONLY IMAGE REFS ===")
for (lcls, fn), cnt in sorted(imgs1.items()):
    found = any((fn + ext) in avail_files for ext in ("", ".png", ".tlg", ".jpg"))
    print(f"  [{lcls}] {fn}: {cnt} (found={found})")

# Also inspect all `lines` or `outlines` across scenes to see if chapters / movies / endings appear there
print("\n=== SAMPLE OUTLINES / LINES ===")
for i in range(1, 18):
    d = json.loads((PATCH_DIR / f"a{i:02d}.txt.json").read_text(encoding="utf-8"))
    print(f"a{i:02d}: outlines={d.get('outlines')}")
    for sc in d["scenes"]:
        lines = sc.get("lines") or []
        non_text_lines = [ln for ln in lines if isinstance(ln, dict) and ln.get("type") not in (0, None)]
        if non_text_lines:
            print(f"  {sc['label']} non-text lines sample:", non_text_lines[:3])
