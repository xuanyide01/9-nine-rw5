"""Verify all 268 portrait combos in XRated=false resolve cleanly to _3.txt layers & _3_*.tlg files, and check all other TLGs."""
import json
from pathlib import Path

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
FG_EXT = ROOT / "probe" / "extracted" / "fgimage"
FG_TXT = ROOT / "probe" / "decoded_text" / "fgimage"
PATCH_DIR = ROOT / "probe" / "patch_scn_decoded"

import tjs_data

def parse_tjs_stand(txt: str):
    return [x for x in tjs_data.loads(txt) if x is not None]

stands = {}
for p in FG_TXT.glob("*.stand"):
    stands[p.name] = parse_tjs_stand(p.read_text(encoding="utf-8"))

# Load .sinfo files
sinfos = {}
for p in (FG_TXT / "info").glob("*.sinfo"):
    stem = p.stem
    dresses = {}  # dress -> list of (kind, diffName, layerPath)
    adds = {}     # addName -> layerPath
    faces = {}    # faceName -> (baseType, layerPath)
    fgnames = {}  # fgName -> list of layerPath (first entry is default eye2/00)
    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.split("#")[0].strip()
        if not line:
            continue
        cols = line.split("\t")
        tag = cols[0].strip()
        if tag == "dress" and len(cols) >= 5:
            dname, kind, diff, lpath = cols[1].strip(), cols[2].strip(), cols[3].strip(), cols[4].strip()
            dresses.setdefault(dname, []).append((kind, diff, lpath))
        elif tag == "add" and len(cols) >= 3:
            adds[cols[1].strip()] = cols[2].strip()
        elif tag == "face" and len(cols) >= 4:
            faces[cols[1].strip()] = (cols[2].strip(), cols[3].strip())
        elif tag == "fgname" and len(cols) >= 3:
            fgnames.setdefault(cols[1].strip(), []).append(cols[2].strip())
    sinfos[stem] = {"dresses": dresses, "adds": adds, "faces": faces, "fgnames": fgnames}

# Load _3.txt layer tables
layer_tables = {}
for p in FG_TXT.rglob("*_3.txt"):
    stem = p.stem[:-2]
    lines = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    cw, ch = map(int, lines[1].strip().split("\t"))
    by_id = {}
    rows = []
    for l in lines[2:]:
        cols = l.split("\t")
        ltype = int(cols[0])
        name = cols[1]
        left, top, w, h = int(cols[2]), int(cols[3]), int(cols[4]), int(cols[5])
        lid = int(cols[9])
        gid = int(cols[10]) if len(cols) > 10 and cols[10].strip() else None
        rec = {"type": ltype, "name": name, "left": left, "top": top, "w": w, "h": h, "id": lid, "gid": gid}
        by_id[lid] = rec
        rows.append(rec)
    # Build full group path for each layer
    by_path = {}
    for r in rows:
        if r["type"] == 0:
            parts = [r["name"]]
            g = r["gid"]
            while g is not None and g in by_id:
                parts.append(by_id[g]["name"])
                g = by_id[g]["gid"]
            fpath = "/".join(reversed(parts))
            r["path"] = fpath
            by_path[fpath] = r
    layer_tables[stem] = {"w": cw, "h": ch, "rows": rows, "by_path": by_path, "dir": p.parent.name}

# Scan XRated=false scenes for all character stand requests
scripts = {f"a{i:02d}.txt": json.loads((PATCH_DIR / f"a{i:02d}.txt.json").read_text(encoding="utf-8")) for i in range(1, 18)}
by_key = {(s, sc["label"].lower()): (s, sc) for s, d in scripts.items() for sc in d["scenes"]}
entry_label = {s: d["scenes"][0]["label"].lower() for s, d in scripts.items()}
vis = set()
stk = [("a01.txt", entry_label["a01.txt"])]
while stk:
    k = stk.pop()
    if k[0] == "@end" or k in vis:
        continue
    vis.add(k)
    s, sc = by_key[k]
    has_adult = any("checkAdult()" in (n.get("eval") or "") for n in (sc.get("nexts") or []))
    for n in sc.get("nexts") or []:
        if has_adult and "checkAdult()" in (n.get("eval") or ""):
            continue
        st = (n.get("storage") or s).lower()
        if st != "start.ks":
            stk.append((st, (n.get("target") or entry_label[st]).lower()))
    for sel in sc.get("selects") or []:
        st = (sel.get("storage") or s).lower()
        stk.append((st, (sel.get("target") or entry_label[st]).lower()))

combos = set()
for k in vis:
    _, sc = by_key[k]
    for t in sc.get("texts") or []:
        env = t[5] if len(t) > 5 and isinstance(t[5], dict) else {}
        for item in env.get("data") or []:
            if isinstance(item, list) and len(item) >= 3 and isinstance(item[2], dict):
                rd = item[2].get("redraw")
                if isinstance(rd, dict) and isinstance(rd.get("imageFile"), dict):
                    imf = rd["imageFile"]
                    fn = imf.get("file") or ""
                    if item[1] == "character" or fn.endswith(".stand"):
                        opts = imf.get("options") or {}
                        combos.add((fn, opts.get("pose", ""), opts.get("dress", ""), opts.get("face", ""), opts.get("add", "")))

print("Total unique combos:", len(combos))
unresolved = []
used_tlgs = set()
for fn, pose, dress, face, add_str in sorted(combos):
    st_list = stands.get(fn, [])
    stem = None
    # Match pose directly against sinfo dresses diffName
    for entry in st_list:
        s = entry["filename"]
        si = sinfos.get(s, {})
        d_items = si.get("dresses", {}).get(dress, [])
        if any(diff == pose for _, diff, _ in d_items):
            stem = s
            break
    if not stem and st_list:
        stem = st_list[0]["filename"]

    si = sinfos[stem]
    lt = layer_tables[stem]
    layers_to_draw = []
    # Dress base & diff
    for kind, diff, lpath in si["dresses"].get(dress, []):
        if not lpath or lpath == "dummy":
            continue
        if kind == "base" or diff == pose:
            if lpath in lt["by_path"]:
                layers_to_draw.append(lt["by_path"][lpath])
            else:
                unresolved.append((fn, pose, dress, face, add_str, f"missing dress layer {stem}:{lpath}"))
    # Add parts (e.g. ':眼鏡ＯＮ')
    if add_str:
        for part in [x.strip() for x in add_str.split(":") if x.strip()]:
            lpath = si["adds"].get(part, "")
            if lpath and lpath != "dummy":
                if lpath in lt["by_path"]:
                    layers_to_draw.append(lt["by_path"][lpath])
                else:
                    unresolved.append((fn, pose, dress, face, add_str, f"missing add layer {stem}:{lpath}"))
    # Face (supports colon-separated fgnames like 顔_呆れ:手_呆れ, and back-pose dummy)
    if face:
        for fpart in [x.strip() for x in face.split(":") if x.strip()]:
            if fpart in si["faces"]:
                _, lpath = si["faces"][fpart]
            elif fpart in si["fgnames"]:
                lpath = si["fgnames"][fpart][0]
            elif len(si["faces"]) == 1 and "通常" in si["faces"] and si["faces"]["通常"][1] == "dummy":
                lpath = "dummy"
            else:
                unresolved.append((fn, pose, dress, face, add_str, f"missing face key {stem}:{fpart}"))
                continue
            if lpath and lpath != "dummy":
                if lpath in lt["by_path"]:
                    layers_to_draw.append(lt["by_path"][lpath])
                else:
                    unresolved.append((fn, pose, dress, face, add_str, f"missing face layer {stem}:{lpath}"))

    for lyr in layers_to_draw:
        tlg_p = FG_EXT / lt["dir"] / f"{stem}_3_{lyr['id']}.tlg"
        if not tlg_p.exists():
            unresolved.append((fn, pose, dress, face, add_str, f"missing tlg {tlg_p.name}"))
        else:
            used_tlgs.add(str(tlg_p))

print("Unresolved portrait combos:", len(unresolved))
for u in unresolved[:20]:
    print(" ", u)
print("Total unique level-3 TLGs needed:", len(used_tlgs))
