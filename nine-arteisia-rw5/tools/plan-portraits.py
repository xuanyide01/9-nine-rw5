"""Plan all 9-nine- XRated=false character portraits at level 3 (780x1080 / 270x270) and generate TLG decode plan."""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import tjs_data

ROOT = Path(__file__).resolve().parents[1]
FG_EXT = ROOT / "probe" / "extracted" / "fgimage"
FG_TXT = ROOT / "probe" / "decoded_text" / "fgimage"
TLG_OUT = ROOT / "probe" / "decoded_tlg"
REPORTS = ROOT / "reports" / "stop1"
TLG_OUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

FACE_FALLBACK_MAP = {
    "不安": ["悲しみ", "苦笑", "呆れ", "通常"],
    "微笑": ["うふふ", "笑み", "通常"],
    "笑み": ["うふふ", "微笑", "通常"],
    "困惑": ["不安", "拗ね", "呆れ", "通常"],
    "にっこり": ["笑み", "うふふ", "通常"],
    "説教": ["真面目", "拗ね", "通常"],
    "真面目": ["通常"],
    "ジト目": ["拗ね", "呆れ", "通常"],
    "驚き": ["きょとん", "慌て", "通常"],
    "きょとん": ["驚き", "通常"],
    "拗ね": ["悲しみ", "苦笑", "通常"],
    "ぷんすか": ["怒り", "拗ね", "通常"],
    "苦笑": ["微笑", "笑み", "通常"],
    "悲しみ": ["不安", "苦笑", "通常"],
    "慌て": ["驚き", "焦り", "通常"],
}

# Load .stand files
stands = {}
for p in FG_TXT.glob("*.stand"):
    stands[p.name] = [x for x in tjs_data.loads(p.read_text(encoding="utf-8")) if x is not None]

# Load .sinfo files
sinfos = {}
for p in (FG_TXT / "info").glob("*.sinfo"):
    stem = p.stem
    dresses = {}
    adds = {}
    faces = {}
    fgnames = {}
    fgalias = {}
    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.split("#")[0].strip()
        if not line:
            continue
        cols = line.split("\t")
        tag = cols[0].strip()
        if tag == "dress" and len(cols) >= 5:
            dresses.setdefault(cols[1].strip(), []).append((cols[2].strip(), cols[3].strip(), cols[4].strip()))
        elif tag == "add" and len(cols) >= 3:
            adds[cols[1].strip()] = cols[2].strip()
        elif tag == "face" and len(cols) >= 4:
            faces[cols[1].strip()] = (cols[2].strip(), cols[3].strip())
        elif tag == "fgname" and len(cols) >= 3:
            fgnames.setdefault(cols[1].strip(), []).append(cols[2].strip())
        elif tag == "fgalias" and len(cols) >= 3:
            fgalias[cols[1].strip()] = [c.strip() for c in cols[2:] if c.strip()]
    sinfos[stem] = {
        "dresses": dresses,
        "adds": adds,
        "faces": faces,
        "fgnames": fgnames,
        "fgalias": fgalias,
    }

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
    layer_tables[stem] = {"w": cw, "h": ch, "rows": rows, "by_path": by_path, "dir": "" if p.parent == FG_TXT else p.parent.name}


def resolve_face_paths(si: dict, face: str) -> tuple[list[str], str]:
    if not face:
        return [], ""
    # Handle single-face dummy (back-view poses like 天Ｄ / 都Ｄ)
    if len(si["faces"]) == 1 and "通常" in si["faces"] and si["faces"]["通常"][1] == "dummy":
        return [], "通常"

    paths = []
    resolved_tokens = []
    for fpart in [x.strip() for x in face.split(":") if x.strip()]:
        if fpart in si["fgalias"]:
            for sub in si["fgalias"][fpart]:
                if sub in si["fgnames"]:
                    paths.append(si["fgnames"][sub][0])
            resolved_tokens.append(fpart)
        elif fpart in si["fgnames"]:
            paths.append(si["fgnames"][fpart][0])
            resolved_tokens.append(fpart)
        elif fpart in si["faces"]:
            _, lp = si["faces"][fpart]
            if lp and lp != "dummy":
                paths.append(lp)
            resolved_tokens.append(fpart)
        else:
            # Semantic fallback
            picked = None
            for cand in FACE_FALLBACK_MAP.get(fpart, ["通常"]):
                if cand in si["faces"]:
                    picked = cand
                    break
            if picked is None and "通常" in si["faces"]:
                picked = "通常"
            if picked is None and si["faces"]:
                picked = next(iter(si["faces"]))
            if picked:
                _, lp = si["faces"][picked]
                if lp and lp != "dummy":
                    paths.append(lp)
                resolved_tokens.append(picked)
    return paths, ":".join(resolved_tokens)


reqs = json.loads((ROOT / "converted" / "image-requests.json").read_text(encoding="utf-8"))
plan = {}
missing = []
tlg_jobs = {}  # src_tlg -> dst_png

# Add sd_m01_asi.tlg for CG compositing
asi_tlg = ROOT / "probe" / "extracted" / "evimage" / "sdcg" / "sd_m01" / "sd_m01_asi.tlg"
asi_png = TLG_OUT / "evimage" / "sd_m01_asi.png"
if asi_tlg.exists():
    tlg_jobs[str(asi_tlg)] = str(asi_png)

for aid, r in reqs.items():
    fn = r["file"]
    if not fn.endswith(".stand"):
        continue
    opts = r.get("options") or {}
    pose = opts.get("pose", "")
    dress = opts.get("dress", "")
    face = opts.get("face", "")
    add_str = opts.get("add", "")

    st_list = stands.get(fn, [])
    stem = None
    for entry in st_list:
        s = entry["filename"]
        d_items = sinfos.get(s, {}).get("dresses", {}).get(dress, [])
        if any(diff == pose for _, diff, _ in d_items):
            stem = s
            break
    if not stem and st_list:
        stem = st_list[0]["filename"]
    if not stem or stem not in sinfos:
        missing.append({"asset": aid, "req": r, "reason": f"unknown stem for {fn}"})
        continue

    si = sinfos[stem]
    lt = layer_tables[stem]
    def collect_dress_layers(dr_name: str):
        out = []
        ok = True
        for kind, diff, lpath in si["dresses"].get(dr_name, []):
            if not lpath or lpath == "dummy":
                continue
            if kind == "base" or diff == pose:
                if lpath in lt["by_path"]:
                    lyr = lt["by_path"][lpath]
                    rel_dir = Path(lt["dir"]) if lt["dir"] else Path(".")
                    if (FG_EXT / rel_dir / f"{stem}_3_{lyr['id']}.tlg").exists():
                        out.append(lyr)
                    else:
                        ok = False
                else:
                    ok = False
        return out, ok

    body_layers, dress_ok = collect_dress_layers(dress)
    if (not dress_ok or not body_layers) and dress != "私服" and "私服" in si["dresses"]:
        fb_layers, fb_ok = collect_dress_layers("私服")
        if fb_ok and fb_layers:
            body_layers, dress_ok = fb_layers, True
    if not dress_ok:
        for kind, diff, lpath in si["dresses"].get(dress, []):
            if not lpath or lpath == "dummy":
                continue
            if kind == "base" or diff == pose:
                if lpath in lt["by_path"]:
                    lyr = lt["by_path"][lpath]
                    rel_dir = Path(lt["dir"]) if lt["dir"] else Path(".")
                    if not (FG_EXT / rel_dir / f"{stem}_3_{lyr['id']}.tlg").exists():
                        missing.append({"asset": aid, "req": r, "reason": f"missing tlg {stem}_3_{lyr['id']}.tlg"})
                else:
                    missing.append({"asset": aid, "req": r, "reason": f"missing dress {stem}:{lpath}"})

    # Put optional accessories (glasses, hairclip) in body key when they vary cleanly
    add_parts = [x.strip() for x in add_str.split(":") if x.strip()]
    for part in add_parts:
        lpath = si["adds"].get(part, "")
        if lpath and lpath != "dummy":
            if lpath in lt["by_path"]:
                body_layers.append(lt["by_path"][lpath])
            else:
                missing.append({"asset": aid, "req": r, "reason": f"missing add {stem}:{lpath}"})

    face_paths, resolved_face = resolve_face_paths(si, face)
    face_layers = []
    for lpath in face_paths:
        rk = lpath if lpath in lt["by_path"] else next((k for k in lt["by_path"] if k.endswith("/" + lpath)), None)
        if rk:
            face_layers.append(lt["by_path"][rk])
        else:
            missing.append({"asset": aid, "req": r, "reason": f"missing face {stem}:{lpath}"})

    # If mascot (ソフィーティアＡ, 270x270), treat full sprite as standalone body (0 expression patches)
    is_mascot = (lt["w"] == 270 and lt["h"] == 270)
    if is_mascot:
        body_layers = body_layers + face_layers
        face_layers = []
        body_key = f"{stem}|{dress}|{pose}|{resolved_face}"
    else:
        body_key = f"{stem}|{dress}|{pose}|{':'.join(add_parts)}"

    for lyr in body_layers + face_layers:
        rel_dir = Path(lt["dir"]) if lt["dir"] else Path(".")
        src_tlg = FG_EXT / rel_dir / f"{stem}_3_{lyr['id']}.tlg"
        dst_png = TLG_OUT / "fgimage" / rel_dir / f"{stem}_3_{lyr['id']}.png"
        if not src_tlg.exists():
            missing.append({"asset": aid, "req": r, "reason": f"missing tlg {src_tlg.name}"})
        else:
            lyr["png"] = str(dst_png)
            tlg_jobs[str(src_tlg)] = str(dst_png)

    plan[aid] = {
        "file": fn,
        "stem": stem,
        "isMascot": is_mascot,
        "canvasW": lt["w"],
        "canvasH": lt["h"],
        "bodyKey": body_key,
        "faceKey": f"{stem}|{resolved_face}" if face_layers else "",
        "bodyLayers": body_layers,
        "faceLayers": face_layers,
    }

tsv_lines = [f"TLG\t{src}\t{dst}" for src, dst in sorted(tlg_jobs.items())]
(REPORTS / "tlg-plan.tsv").write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")
(REPORTS / "portrait-plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
(REPORTS / "portrait-plan-missing.json").write_text(json.dumps(missing, ensure_ascii=False, indent=2), encoding="utf-8")

print(json.dumps({
    "plannedPortraits": len(plan),
    "uniqueBodyKeys": len({v["bodyKey"] for v in plan.values()}),
    "uniqueFaceKeys": len({v["faceKey"] for v in plan.values() if v["faceKey"]}),
    "uniqueTlgsToDecode": len(tlg_jobs),
    "missingCount": len(missing),
}, indent=2, ensure_ascii=False))
if missing:
    raise SystemExit(2)
