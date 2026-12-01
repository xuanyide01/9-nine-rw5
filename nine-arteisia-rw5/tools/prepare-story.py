"""Compile 9-nine- episode (XRated=false, Simplified Chinese patch) into converted/graph.json, n*.json, image-requests.json, and coverage_report.json."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from story_text import normalize_dialogue, normalize_speaker

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "episode.json").read_text("utf-8"))
PATCH_DIR = ROOT / "probe" / "patch_scn_decoded"
DATA_DIR = ROOT / "probe" / "data_scn_decoded"
DEC_TXT = ROOT / "probe" / "decoded_text"
OUT = ROOT / "converted"
REPORTS = ROOT / "reports" / "stop1"
OUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

for old in OUT.glob("n*.json"):
    old.unlink()

XPOS_BY_POS = {
    "左奥": -600, "左前３": -450, "左端": -350, "左": -250, "左中": -180,
    "中": 0, "右中": 180, "右": 250, "右端": 350, "右前３": 450, "右奥": 600,
}

FULLSCREEN_LAYER_RE = re.compile(r"^(?:bg\d|large_bg\d|ev\d|large_ev\d|sd\d|large_sd\d|width,\d+,height,\d+,color,0x)", re.I)

BLOCK_LABELS = {}
EXBUTTON_LABELS = {}

def load_non_adult_remaps():
    img_map = {}
    p_img = DEC_TXT / "data/main/imagenamemap.txt"
    if p_img.exists():
        for raw in p_img.read_text("utf-8").splitlines():
            s = raw.split("#")[0].strip()
            if not s:
                continue
            cols = [c.strip() for c in s.split("\t") if c.strip()]
            if len(cols) >= 3 and any(k in cols[2] for k in ("!checkAdult()", "!SystemConfig.XRated")):
                img_map[cols[0].lower()] = cols[1]
    dress_map = {}
    p_dr = DEC_TXT / "data/main/imagedressmap.txt"
    if p_dr.exists():
        for raw in p_dr.read_text("utf-8").splitlines():
            s = raw.split("#")[0].strip()
            if not s:
                continue
            cols = [c.strip() for c in s.split("\t") if c.strip()]
            if len(cols) >= 4 and "!checkAdult()" in cols[3]:
                dress_map[(cols[0].lower(), cols[1])] = cols[2]
    return img_map, dress_map

NON_ADULT_IMG_REMAP, NON_ADULT_DRESS_REMAP = load_non_adult_remaps()

def compact(x) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))

def load_scripts(src_dir: Path) -> dict[str, dict]:
    out = {}
    for fn in sorted(src_dir.glob("*.txt.json")):
        d = json.loads(fn.read_text(encoding="utf-8"))
        out[d["name"].lower()] = d
    return out

patch_scripts = load_scripts(PATCH_DIR)
data_scripts = load_scripts(DATA_DIR)
ordered_scripts = sorted(patch_scripts.keys())

# Build chapter map covering all sub-scripts belonging to each chapter
chapter_by_script = {}
prefix_to_chap = {}
for sc_name, title in CFG["chapters"]:
    m = re.match(r"^(extra_\d+)", sc_name.lower())
    if m:
        prefix_to_chap[m.group(1)] = title
    chapter_by_script[sc_name.lower()] = title

def chapter_for_script(sname: str) -> str:
    low = sname.lower()
    if low in chapter_by_script:
        return chapter_by_script[low]
    m = re.match(r"^(extra_\d+)", low)
    if m and m.group(1) in prefix_to_chap:
        return prefix_to_chap[m.group(1)]
    return low[:-4]

# 1. Coverage report
coverage_items = []
total_scenes_orig = total_scenes_patch = total_texts_orig = total_texts_patch = total_missing_cn = 0
for sname in ordered_scripts:
    ps_list = patch_scripts[sname]["scenes"]
    ds_list = data_scripts[sname]["scenes"]
    assert len(ps_list) == len(ds_list), f"Scene count mismatch in {sname}"
    t_orig = sum(len(sc.get("texts") or []) for sc in ds_list)
    t_patch = sum(len(sc.get("texts") or []) for sc in ps_list)
    miss_cn = 0
    for ps in ps_list:
        for t in ps.get("texts") or []:
            lang = t[1] if len(t) > 1 and isinstance(t[1], list) else []
            cn_arr = lang[0] if len(lang) > 0 and isinstance(lang[0], list) else None
            cn_txt = (cn_arr[1] if cn_arr and len(cn_arr) > 1 else "") or ""
            if not cn_txt.strip():
                miss_cn += 1
    total_scenes_orig += len(ds_list)
    total_scenes_patch += len(ps_list)
    total_texts_orig += t_orig
    total_texts_patch += t_patch
    total_missing_cn += miss_cn
    coverage_items.append({
        "script": sname,
        "origScenes": len(ds_list),
        "patchScenes": len(ps_list),
        "origTexts": t_orig,
        "patchTexts": t_patch,
        "missingCn": miss_cn,
        "coveragePct": 100.0 if (t_orig == t_patch and miss_cn == 0) else 0.0,
    })

# 2. Trace XRated=false & Steam age_version==0 reachability
raw_by_low = {}
entry_label_by_low = {}
for sname in ordered_scripts:
    sdata = patch_scripts[sname]
    entry_label_by_low[sname] = sdata["scenes"][0]["label"].lower()
    for sc in sdata["scenes"]:
        raw_by_low[(sname, sc["label"].lower())] = (sname, sc)

def resolve_pair(storage: str, target: str, cur_script: str):
    st = (storage or cur_script).lower()
    if st == "start.ks":
        return ("@end", (target or "").lower())
    tg = (target or entry_label_by_low[st]).lower()
    assert (st, tg) in raw_by_low, f"Missing scene {(st, tg)}"
    return (st, tg)

def resolve_select_target(opt: dict, sc_obj: dict, cur_script: str):
    if opt.get("storage") or opt.get("target"):
        return resolve_pair(opt.get("storage", ""), opt.get("target", ""), cur_script)
    nxts = pick_nexts(sc_obj, cur_script)
    assert nxts, f"Select without target and without nexts in {cur_script}:{sc_obj.get('label')}"
    return nxts[0]["to"]

def pick_nexts(sc_obj, cur_script: str):
    raw_nexts = [
        n for n in (sc_obj.get("nexts") or [])
        if n.get("storage") or n.get("target")
    ]
    non_adult_forced = [
        n for n in raw_nexts
        if re.sub(r"\s+", "", n.get("eval") or "") in ("!checkAdult()", "sf.age_version==0")
    ]
    if non_adult_forced:
        return [
            {"to": resolve_pair(n.get("storage", ""), n.get("target", ""), cur_script), "eval": ""}
            for n in non_adult_forced
        ]
    has_adult_branch = any(re.sub(r"\s+", "", n.get("eval") or "") == "checkAdult()" for n in raw_nexts)
    out = []
    for n in raw_nexts:
        ev = (n.get("eval") or "").strip()
        if re.sub(r"\s+", "", ev) == "checkAdult()":
            continue
        clean_ev = "" if has_adult_branch else ev
        out.append({"to": resolve_pair(n.get("storage", ""), n.get("target", ""), cur_script), "eval": clean_ev})
    return out

reachable = set()
stack = [(CFG["startScript"].lower(), entry_label_by_low[CFG["startScript"].lower()])]
for sc_name, _ in CFG["chapters"]:
    low_sc = sc_name.lower()
    if low_sc == "e08.txt" and low_sc in entry_label_by_low:
        stack.append((low_sc, entry_label_by_low[low_sc]))
while stack:
    node = stack.pop()
    if node[0] == "@end" or node in reachable:
        continue
    reachable.add(node)
    sname, sc = raw_by_low[node]
    for nxt in pick_nexts(sc, sname):
        stack.append(nxt["to"])
    for opt in sc.get("selects") or []:
        stack.append(resolve_select_target(opt, sc, sname))

all_keys = [(s, sc["label"].lower()) for s in ordered_scripts for sc in patch_scripts[s]["scenes"]]
excluded_r18 = [
    {"script": s, "label": l, "texts": len(raw_by_low[(s, l)][1].get("texts") or [])}
    for (s, l) in all_keys
    if (s, l) not in reachable
]

coverage_report = {
    "patchSource": str(Path(CFG["patchRoot"]) / "unencrypted.xp3"),
    "baseSource": str(Path(CFG["gameRoot"]) / "data.xp3"),
    "scriptsTotal": len(ordered_scripts),
    "origScenesTotal": total_scenes_orig,
    "patchScenesTotal": total_scenes_patch,
    "origTextsTotal": total_texts_orig,
    "patchTextsTotal": total_texts_patch,
    "missingCnTotal": total_missing_cn,
    "xratedMode": False,
    "activeNonR18Scenes": len(reachable),
    "activeNonR18Texts": sum(len(raw_by_low[k][1].get("texts") or []) for k in reachable),
    "excludedR18Scenes": excluded_r18,
    "perScript": coverage_items,
}
(REPORTS / "coverage_report.json").write_text(json.dumps(coverage_report, ensure_ascii=False, indent=2), encoding="utf-8")

# 3. Assign deterministic node IDs n0..n{N-1}
ordered_active = []
for sname in ordered_scripts:
    for sc in patch_scripts[sname]["scenes"]:
        key = (sname, sc["label"].lower())
        if key in reachable:
            ordered_active.append((key, sname, sc))

scene_ids = {key: f"n{i}" for i, (key, _, _) in enumerate(ordered_active)}
entry_nodes = {}
for sname in ordered_scripts:
    k = (sname, entry_label_by_low[sname])
    if k in scene_ids:
        entry_nodes[sname] = scene_ids[k]

# 4. Image request collector
images = {}
requests = {}

def request(file: str, options=None) -> str:
    low = file.lower()
    if low in NON_ADULT_IMG_REMAP:
        file = NON_ADULT_IMG_REMAP[low]
    key = compact([file, options or {}])
    if key not in requests:
        aid = f"a{len(requests)}"
        requests[key] = aid
        images[aid] = {"file": file, "options": options or {}}
    return requests[key]

def action_map(o: dict) -> dict:
    out = {}
    for a in o.get("action") or []:
        if isinstance(a, list) and len(a) > 1 and isinstance(a[1], (int, float, str)):
            out[a[0]] = a[1]
    return out

def base_char_name(name: str) -> str:
    return re.sub(r"[０-９0-9Ａ-ＺA-Z]+$", "", name or "")


def filter_duplicate_chars(chars: list[dict]) -> list[dict]:
    by_base: dict[str, list[dict]] = {}
    for o in chars:
        by_base.setdefault(base_char_name(o["name"]), []).append(o)
    kept_set = set()
    for grp in by_base.values():
        cands = grp
        if len(cands) > 1 and any(not c["clip"] for c in cands):
            cands = [c for c in cands if not c["clip"]]
        if len(cands) > 1 and any(abs(c["y"]) < 120 for c in cands):
            cands = [c for c in cands if abs(c["y"]) < 120]
        if len(cands) > 1 and any(not c["blurred"] for c in cands):
            cands = [c for c in cands if not c["blurred"]]
        if len(cands) > 1:
            cands_sorted = sorted(cands, key=lambda c: (c["z"], -c["order"]))
            picked = []
            for c in cands_sorted:
                if all(abs(c["x"] - k["x"]) >= 80 for k in picked):
                    picked.append(c)
            if len(picked) > 3:
                # Keep left, center, and right silhouettes for Watch 432px stage clarity
                picked_by_x = sorted(picked, key=lambda c: c["x"])
                picked = [picked_by_x[0], picked_by_x[len(picked_by_x) // 2], picked_by_x[-1]]
            cands = picked
        for c in cands:
            kept_set.add(id(c))
    kept = [c for c in chars if id(c) in kept_set]
    unclipped = [c for c in kept if not c["clip"]]
    for c in kept:
        clip = c["clip"]
        if clip and unclipped and any(abs(c["x"] - u["x"]) < 260 for u in unclipped):
            if "right" in clip or clip == "cutin_mask01":
                c["x"] = max(c["x"], 300)
            elif "left" in clip or clip == "cutin_mask02":
                c["x"] = min(c["x"], -300)
    return kept


def art(env) -> dict:
    if not isinstance(env, dict):
        return {"background": request("black", {}), "sprites": []}
    active = []
    asi_active = False
    for item in env.get("data") or []:
        if not isinstance(item, list) or len(item) < 3:
            continue
        name, cls, o = item[0], item[1], item[2]
        if not isinstance(o, dict):
            continue
        if o.get("showmode") not in (1, 3) or not isinstance(o.get("redraw"), dict):
            continue
        rd = o["redraw"]
        f = rd.get("imageFile") or {}
        file = f.get("file")
        if not file:
            continue
        if cls == "layer" and file.lower() == "sd_m01_asi":
            asi_active = True
            continue
        if cls not in ("stage", "event", "character", "character2", "layer"):
            continue
        if cls == "layer" and not FULLSCREEN_LAYER_RE.match(file):
            continue
        pos_name = rd.get("posName")
        disp = rd.get("disp")
        if cls in ("character", "character2") and disp in (3, 4):
            continue
        ac = action_map(o)
        if ac.get("opacity", 255) == 0 or ac.get("visvalue", 100) == 0:
            continue
        opts = dict(f.get("options") or {})
        if cls in ("character", "character2") and opts.get("dress"):
            d_key = (file.lower(), opts["dress"])
            if d_key in NON_ADULT_DRESS_REMAP:
                opts["dress"] = NON_ADULT_DRESS_REMAP[d_key]
        clip_img = ((rd.get("clip") or {}).get("image") or "").lower()
        blurred = any(isinstance(r, list) and r and r[0] == "doBoxBlur" for r in (f.get("redraw") or []))
        x_val = ac["xpos"] if "xpos" in ac else XPOS_BY_POS.get(pos_name, 0)
        y_val = ac.get("ypos", 0)
        active.append({
            "name": name,
            "file": file,
            "options": opts,
            "class": cls,
            "position": pos_name,
            "action": ac,
            "clip": clip_img,
            "blurred": blurred,
            "x": x_val,
            "y": y_val,
            "z": float(ac.get("zpos", 233.0 if cls == "stage" else 0.0)),
            "order": int(ac.get("order", 0)) if isinstance(ac.get("order"), (int, float)) else 0,
        })

    backs = [o for o in active if o["class"] in ("stage", "event")]
    full_layers = [o for o in active if o["class"] == "layer"]
    all_backs = backs + full_layers
    back = min(all_backs, key=lambda o: o["z"]) if all_backs else {"file": "black", "options": {}, "z": 999.0}
    bg_opts = dict(back["options"])
    if asi_active and back["file"].lower().startswith("sd_m01"):
        bg_opts["asi"] = 1
    sd_overlay_items = [
        (int(action_map(it[2]).get("order", 0)), ((it[2].get("redraw") or {}).get("imageFile") or {}).get("file") or "")
        for it in (env.get("data") or [])
        if isinstance(it, list) and len(it) >= 3 and isinstance(it[2], dict)
        and it[1] == "layer" and it[2].get("showmode") in (1, 3)
        and action_map(it[2]).get("opacity", 255) != 0
        and action_map(it[2]).get("visvalue", 100) != 0
        and re.match(r"^sd_z0[12]_(?!base)", ((it[2].get("redraw") or {}).get("imageFile") or {}).get("file") or "", re.I)
    ]
    if back["file"].lower().startswith("sd_z0") and sd_overlay_items:
        bg_opts["overlays"] = [fn for _, fn in sorted(sd_overlay_items)]
    elif back["file"].lower() == "red":
        has_horror = any(
            isinstance(it, list) and len(it) >= 3 and isinstance(it[2], dict)
            and it[1] == "layer" and it[2].get("showmode") in (1, 3)
            and action_map(it[2]).get("opacity", 255) != 0
            and action_map(it[2]).get("visvalue", 100) != 0
            and (((it[2].get("redraw") or {}).get("imageFile") or {}).get("file") or "").lower() == "efxbg_horror"
            for it in (env.get("data") or [])
        )
        if has_horror:
            bg_opts["overlays"] = ["efxbg_horror"]
    bg = request(back["file"], bg_opts)

    char_candidates = [
        o for o in active
        if o["class"] in ("character", "character2") and o["z"] <= back["z"]
    ]
    kept_chars = filter_duplicate_chars(char_candidates)

    sprites = []
    for o in sorted(kept_chars, key=lambda o: (-o["z"], o["order"])):
        ac = o["action"]
        a = request(o["file"], o["options"])
        sprites.append({
            "asset": a,
            "position": o["position"],
            "x": o["x"],
            "y": o["y"],
            "zx": ac.get("zoomx", 100),
            "zy": ac.get("zoomy", 100),
            "z": o["z"],
            "opacity": ac.get("opacity", 255),
        })
    return {"background": bg, "sprites": sprites}

LOOP_VAR = CFG["loopVar"]
CF_VAR = CFG["cfVar"]

AFTER_VARS = {"after_miyako", "after_sora", "after_haruka", "after_noa"}

def _parse_val(raw_val: str):
    if raw_val == "true":
        return 1
    if raw_val == "false":
        return 0
    if re.fullmatch(r"-?\d+", raw_val):
        return int(raw_val)
    return None

def parse_assign_expr(expr: str) -> list:
    effects = []
    s = (expr or "").replace(" ", "")
    if not s:
        return effects
    # Handle chained assignments e.g. f.after_miyako=f.after_sora=f.after_haruka=f.after_noa=false
    if s.count("=") >= 2 and "," not in s:
        parts = s.split("=")
        val = _parse_val(parts[-1])
        if val is None:
            return effects
        for lhs in parts[:-1]:
            if lhs.startswith(("f.", "sf.")):
                k = lhs.split(".", 1)[1]
                if k == LOOP_VAR:
                    effects.append(["loop1", "=", val])
                    effects.append([k, "=", val])
                elif k == CF_VAR:
                    effects.append(["clear_true", "=", val])
                    effects.append([k, "=", val])
                elif k == "titleBgSelect":
                    effects.append(["titleBg", "=", val])
                else:
                    effects.append([k, "=", val])
                    if k in AFTER_VARS and val == 1:
                        effects.append(["loop1", "=", 1])
                        effects.append([LOOP_VAR, "=", 1])
        return effects

    for tok in [x.strip() for x in expr.split(",") if x.strip()]:
        t = tok.replace(" ", "")
        if t.endswith("++") and t.startswith("f."):
            effects.append([t[2:-2], "+", 1])
        elif "=" in t:
            lhs, rhs = t.split("=", 1)
            val = _parse_val(rhs)
            if val is None:
                continue
            k = lhs.split(".", 1)[1] if "." in lhs else lhs
            if k == LOOP_VAR:
                effects.append(["loop1", "=", val])
                effects.append([k, "=", val])
            elif k == CF_VAR:
                effects.append(["clear_true", "=", val])
                effects.append([k, "=", val])
            elif k == "titleBgSelect":
                effects.append(["titleBg", "=", val])
            else:
                effects.append([k, "=", val])
                if k in AFTER_VARS and val == 1:
                    effects.append(["loop1", "=", 1])
                    effects.append([LOOP_VAR, "=", 1])
    return effects

def parse_eval_list(evals) -> list:
    effects = []
    for item in evals or []:
        if isinstance(item, list) and len(item) >= 2:
            k, v = str(item[0]), item[1]
            if k == "sf.titleBgSelect":
                effects.append(["titleBg", "=", int(v)])
            elif k == f"sf.{LOOP_VAR}":
                effects.append(["loop1", "=", int(v)])
                effects.append([LOOP_VAR, "=", int(v)])
            elif k == f"sf.{CF_VAR}":
                effects.append(["clear_true", "=", int(v)])
                effects.append([CF_VAR, "=", int(v)])
            elif k.startswith("f.") and not k.startswith("f.chart"):
                val = 1 if v in (True, "true") else 0 if v in (False, "false") else (int(v) if str(v).lstrip("-").isdigit() else v)
                effects.append([k[2:], "=", val])
        elif isinstance(item, str):
            effects.extend(parse_assign_expr(item))
    return effects

def parse_cond(cond: str):
    if not cond:
        return None
    s = cond.replace(" ", "")
    if "||" in s:
        return ["any"] + [parse_cond(p) for p in s.split("||") if p]
    if "&&" in s:
        return ["all"] + [parse_cond(p) for p in s.split("&&") if p]
    if s.startswith("!"):
        var = s[1:].split(".", 1)[-1]
        return [var, "==", 0]
    m = re.fullmatch(r"(?:f|sf)\.([A-Za-z0-9_]+)(==|!=|<=|>=|<|>)(-?\d+|true|false)", s)
    if m:
        var, op, rv = m.groups()
        val = 1 if rv == "true" else 0 if rv == "false" else int(rv)
        return [var, op, val]
    if re.fullmatch(r"(?:f|sf)\.[A-Za-z0-9_]+", s):
        return [s.split(".", 1)[1], "!=", 0]
    raise ValueError(f"Unrecognized condition: {cond}")

# 5. Compile active nodes
nodes = {}
frames_total = choices_total = maxsprites = 0
warnings = []
ops_nodes = []
omitted_movies = []
bgm_refs = set()

def pick_best_text_index(line):
    if isinstance(line, int):
        return line
    return None


for key_pair, sname, sc in ordered_active:
    key = scene_ids[key_pair]
    texts = sc.get("texts") or []
    frames = []
    ops = []
    chap = chapter_for_script(sname)

    for line in sc.get("lines") or []:
        t_idx = pick_best_text_index(line)
        if t_idx is not None:
            if t_idx - 1 >= len(texts):
                warnings.append({"scene": key, "issue": "text index out of range", "line": t_idx})
                continue
            t = texts[t_idx - 1]
            lang = t[1] if len(t) > 1 and isinstance(t[1], list) else []
            cn_arr = lang[0] if len(lang) > 0 and isinstance(lang[0], list) else None
            if cn_arr is None:
                warnings.append({"scene": key, "issue": "missing cn array", "line": t_idx})
                continue
            cn_disp = (cn_arr[0] if len(cn_arr) > 0 and cn_arr[0] else "") or ""
            jp_spk = (t[0] or "") if len(t) > 0 else ""
            speaker = normalize_speaker(cn_disp.strip() or jp_spk)
            raw_txt = (cn_arr[1] if len(cn_arr) > 1 and cn_arr[1] else "") or ""
            text = normalize_dialogue(raw_txt)
            env = t[4] if len(t) > 4 and isinstance(t[4], dict) else {}
            for item in env.get("data") or []:
                if isinstance(item, list) and len(item) >= 3 and item[1] == "bgm" and isinstance(item[2], dict):
                    rep = item[2].get("replay") or {}
                    if rep.get("filename"):
                        bgm_refs.add(rep["filename"].lower())
            a = art(env)
            maxsprites = max(maxsprites, len(a["sprites"]))
            frames.append({"speaker": speaker, "text": text, "art": a, "chapter": chap})
            frames_total += 1
        elif isinstance(line, list) and len(line) >= 3 and line[0] == "sysmovie" and line[1] == "file":
            mfile = str(line[2] or "").lower()
            if mfile == "op":
                ops.append(len(frames))
                frames.append({"kind": "op"})
            elif mfile:
                omitted_movies.append({"scene": key, "script": sname, "file": mfile, "atFrame": len(frames)})
        elif isinstance(line, list) and len(line) >= 3 and line[0] == "envupdate":
            for u in (line[2] or []):
                if isinstance(u, dict) and u.get("name") == "foremovie" and u.get("showmode") == 1:
                    mfile = ((u.get("redraw") or {}).get("imageFile") or {}).get("file") or ""
                    if mfile.lower() in ("nine_op.mpg", "nine5_ed.mpg", "op"):
                        ops.append(len(frames))
                        frames.append({"kind": "op"})
                    elif mfile:
                        omitted_movies.append({"scene": key, "script": sname, "file": mfile, "atFrame": len(frames)})

    if ops:
        ops_nodes.append({"node": key, "script": sname, "at": ops})

    choices = []
    for opt in sc.get("selects") or []:
        if opt.get("enabled") == "0":
            continue
        lang = opt.get("language") or []
        cn_obj = lang[2] if len(lang) > 2 and isinstance(lang[2], dict) else (lang[0] if len(lang) > 0 and isinstance(lang[0], dict) else {})
        label = (opt.get("text") or cn_obj.get("text") or "").strip()
        if not label and opt.get("block"):
            label = BLOCK_LABELS.get(opt["block"], opt["block"])
        if not label and opt.get("exbutton"):
            label = EXBUTTON_LABELS.get(opt["exbutton"], opt["exbutton"])
        label = normalize_dialogue(label)
        st, tg = resolve_select_target(opt, sc, sname)
        to_id = "@end" if st == "@end" else scene_ids[(st, tg)]
        ceff = parse_assign_expr(opt.get("exp") or "")
        if not ceff:
            ceff = [[f"flavor_{key}", "=", len(choices)]]
        c_item = {"text": label, "to": to_id, "effects": ceff}
        if opt.get("eval"):
            c_item["when"] = parse_cond(opt["eval"])
        choices.append(c_item)
        choices_total += 1

    nexts = []
    seen_edges = set()
    for n in pick_nexts(sc, sname):
        pair = n["to"]
        to_id = "@end" if pair[0] == "@end" else scene_ids[pair]
        cond = parse_cond(n["eval"])
        sig = (to_id, compact(cond))
        if sig in seen_edges:
            continue
        seen_edges.add(sig)
        nexts.append({"to": to_id, "when": cond})

    node_effects = parse_eval_list(sc.get("preevals")) + parse_eval_list(sc.get("postevals"))
    complete = []
    if any(ef[0] == "loop1" and ef[2] == 1 for ef in node_effects) or any(any(ef[0] == "loop1" and ef[2] == 1 for ef in c["effects"]) for c in choices):
        complete.append("loop1")
    if any(ef[0] == "clear_true" and ef[2] == 1 for ef in node_effects) or (sname != "e08.txt" and any(n["to"] == "@end" for n in nexts)):
        if "true" not in complete:
            complete.append("true")
    if sname == "e08.txt" and any(n["to"] == "@end" for n in nexts):
        if "omk" not in complete:
            complete.append("omk")

    node_title = f"{chap} · {sc['label'].lstrip('*')}"
    nodes[key] = {
        "title": node_title,
        "chapter": chap,
        "script": sname,
        "label": sc["label"],
        "count": len(frames),
        "ops": ops,
        "effects": node_effects,
        "nexts": nexts,
        "choices": choices,
        "complete": complete,
    }
    (OUT / f"{key}.json").write_text(compact(frames), encoding="utf-8")

# 6. Chapter directory
chapters = []
for sc_name, title in CFG["chapters"]:
    low = sc_name.lower()
    nid = entry_nodes[low]
    # Find first text preview even if entry node delegates directly
    first_txt = ""
    vis_p = set()
    cur_id = nid
    while cur_id and cur_id != "@end" and cur_id not in vis_p:
        vis_p.add(cur_id)
        for fr in json.loads((OUT / f"{cur_id}.json").read_text("utf-8")):
            if fr.get("text"):
                first_txt = fr["text"][:28]
                break
        if first_txt or not nodes[cur_id]["nexts"]:
            break
        cur_id = nodes[cur_id]["nexts"][0]["to"]
    chapters.append({"id": low[:-4], "script": low, "title": title, "node": nid, "preview": first_txt})

graph = {
    "version": 1,
    "start": entry_nodes[CFG["startScript"].lower()],
    "endings": [
        {"id": "true", "name": CFG["trueEndName"], "description": CFG["trueEndDesc"]},
    ],
    "chapters": chapters,
    "nodes": nodes,
    "migrations": {},
}

(OUT / "graph.json").write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "image-requests.json").write_text(json.dumps(images, ensure_ascii=False, indent=2), encoding="utf-8")

compile_report = {
    "scriptsCompiled": len(ordered_scripts),
    "chaptersCount": len(chapters),
    "activeNodes": len(nodes),
    "excludedR18Scenes": len(excluded_r18),
    "framesTotal": frames_total,
    "choicesTotal": choices_total,
    "imageRequestsTotal": len(images),
    "maxSpritesPerFrame": maxsprites,
    "opNodes": ops_nodes,
    "omittedMovies": omitted_movies,
    "bgmRefsInStory": sorted(bgm_refs),
    "warnings": warnings,
}
(REPORTS / "story-compile-report.json").write_text(json.dumps(compile_report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(compile_report, ensure_ascii=False, indent=2))
