"""Inspect chapter names, text formatting tokens, gallery CG coverage, and portrait combos in XRated=false."""
import collections
import json
import re
from pathlib import Path

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
PATCH_DIR = ROOT / "probe" / "patch_scn_decoded"
DEC_TXT = ROOT / "probe" / "decoded_text"
NAME_MAP = json.loads((ROOT / "reports" / "stop0" / "name-map.json").read_text(encoding="utf-8"))

# 1. Check sysscn files & custom.tjs for chapter names or scene titles
sysscn_dir = DEC_TXT / "data" / "sysscn"
if sysscn_dir.exists():
    print("sysscn files:", sorted(p.name for p in sysscn_dir.rglob("*") if p.is_file()))

# 2. Load 17 scripts and find XRated=false scenes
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

vis = set()
stack = [("a01.txt", entry_label["a01.txt"])]
while stack:
    k = stack.pop()
    if k[0] == "@end" or k in vis:
        continue
    vis.add(k)
    sname, sc = by_key[k]
    raw_nexts = sc.get("nexts") or []
    has_adult = any("checkAdult()" in (n.get("eval") or "") for n in raw_nexts)
    for n in raw_nexts:
        ev = (n.get("eval") or "").strip()
        if has_adult and "checkAdult()" in ev:
            continue
        st = (n.get("storage") or sname).lower()
        if st != "start.ks":
            tg = (n.get("target") or entry_label[st]).lower()
            stack.append((st, tg))
    for sel in sc.get("selects") or []:
        st = (sel.get("storage") or sname).lower()
        tg = (sel.get("target") or entry_label[st]).lower()
        stack.append((st, tg))

# 3. Inspect text formatting tokens in CN texts
pct_tokens = collections.Counter()
speakers = collections.Counter()
chars = set()
first_lines_per_script = {}

for i in range(1, 18):
    sname = f"a{i:02d}.txt"
    for sc in scripts[sname]["scenes"]:
        if (sname, sc["label"].lower()) not in vis:
            continue
        for t in sc.get("texts") or []:
            spk = t[0] or ""
            if spk:
                speakers[spk] += 1
                chars.update(spk)
            lang = t[2]
            cn_arr = lang[2] if len(lang) > 2 and lang[2] else []
            # cn_arr structure: [dispName, rawText, plainText?, searchText?]
            cn_disp = cn_arr[0] if len(cn_arr) > 0 and cn_arr[0] else ""
            cn_raw = cn_arr[1] if len(cn_arr) > 1 and cn_arr[1] else ""
            cn_plain = cn_arr[2] if len(cn_arr) > 2 and cn_arr[2] else cn_raw
            if cn_disp:
                speakers[cn_disp] += 1
                chars.update(cn_disp)
            for m in re.finditer(r"%[^;]*;", str(cn_raw)):
                pct_tokens[m.group(0)] += 1
            if sname not in first_lines_per_script and cn_plain:
                first_lines_per_script[sname] = (cn_disp or spk, str(cn_plain)[:45])
            chars.update(str(cn_plain))

print("\nSpeakers:", dict(speakers))
print("\n%...; tokens:", pct_tokens.most_common(30))
print("\nFirst line per script:")
for k, v in sorted(first_lines_per_script.items()):
    print(f"  {k}: {v}")

# 4. Check non-ASCII / special punctuation / Zhuyin chars in CN text
special_chars = sorted(c for c in chars if not ('\u4e00' <= c <= '\u9fff') and ord(c) > 127)
print("\nNon-CJK >127 chars in CN text:", "".join(special_chars))

# 5. Check cglist.csv + sdcglist.csv vs evimage.xp3
ev_names = {
    Path(e["resolvedName"]).stem.lower(): e["resolvedName"]
    for e in NAME_MAP["evimage.xp3"]
    if not e.get("isGarbage") and e.get("resolvedName")
}
print("\nevimage stems count:", len(ev_names))
for rel in ("data/main/cglist.csv", "data/main/sdcglist.csv"):
    print(f"=== {rel} ===")
    for line in (DEC_TXT / rel).read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(":"):
            continue
        parts = [x.strip() for x in s.split(",") if x.strip()]
        if len(parts) >= 2:
            thum = parts[0]
            items = parts[1:]
            found_items = [it for it in items if it.split("|")[0].lower() in ev_names]
            print(f"  {thum}: total={len(items)} in_base_evimage={len(found_items)} items={items}")

# 6. Check all stand combos in XRated=false & verify layer resolution
combos_by_char = collections.defaultdict(set)
for k in vis:
    _, sc = by_key[k]
    for t in sc.get("texts") or []:
        env = t[5] if len(t) > 5 and isinstance(t[5], dict) else {}
        for item in env.get("data") or []:
            if not isinstance(item, list) or len(item) < 3 or not isinstance(item[2], dict):
                continue
            lcls, ldata = item[1], item[2]
            rd = ldata.get("redraw")
            if isinstance(rd, dict) and isinstance(rd.get("imageFile"), dict):
                imf = rd["imageFile"]
                fn = imf.get("file") or ""
                if lcls == "character" or fn.endswith(".stand"):
                    opts = imf.get("options") or {}
                    combos_by_char[fn].add((
                        opts.get("pose", ""),
                        opts.get("dress", ""),
                        opts.get("face", ""),
                        opts.get("add", ""),
                    ))

print("\nPortrait combos per character in XRated=false:")
for ch, cs in sorted(combos_by_char.items()):
    print(f"  {ch}: {len(cs)} combos, poses={sorted(set(x[0] for x in cs))}, dresses={sorted(set(x[1] for x in cs))}, adds={sorted(set(x[3] for x in cs))}")
