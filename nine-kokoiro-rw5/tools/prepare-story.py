"""Compile 9-nine- (XRated=false, Simplified Chinese patch) into converted/graph.json, n*.json, image-requests.json, and coverage_report.json."""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from story_text import normalize_dialogue, normalize_speaker

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
PATCH_DIR = ROOT / "probe" / "patch_scn_decoded"
DATA_DIR = ROOT / "probe" / "data_scn_decoded"
OUT = ROOT / "converted"
REPORTS = ROOT / "reports" / "stop1"
OUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

for old in OUT.glob("n*.json"):
    old.unlink()

SPEAKER_FALLBACK = {
    "ソフィーティア": "苏菲堤雅",
    "・ソフィーティア": "・苏菲堤雅",
    "春風": "春风",
    "希亜": "希亚",
    "都の祖父": "都的祖父",
    "狂った男子生徒": "发狂的男学生",
}

CHAPTER_NAMES = {
    "a01.txt": "第01章",
    "a02.txt": "第02章",
    "a03.txt": "第03章",
    "a04.txt": "第04章",
    "a05.txt": "第05章",
    "a06.txt": "第06章",
    "a07.txt": "第07章",
    "a08.txt": "第08章",
    "a09.txt": "第09章 · 轮回",
    "a10.txt": "第10章 · 终结",
    "a11.txt": "第11章 · 都线",
    "a12.txt": "第12章 · 都线",
    "a13.txt": "第13章 · 都线",
    "a14.txt": "第14章 · 都线",
    "a15.txt": "第15章 · 都线",
    "a16.txt": "第16章 · 都线",
    "a17.txt": "第17章 · 尾声",
}

# Exact 9-nine- 1280px stage positions from data/main/envinit.tjs
XPOS_BY_POS = {
    "左奥": -600, "左前３": -450, "左端": -350, "左": -250, "左中": -180,
    "中": 0, "右中": 180, "右": 250, "右端": 350, "右前３": 450, "右奥": 600,
}

# Full-screen CG/BG names that sometimes appear on `layer0` (class="layer") with no stage/event
FULLSCREEN_LAYER_RE = re.compile(r"^(?:bg\d|large_bg\d|ev\d|large_ev\d|sd_m\d)", re.I)


def compact(x) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def load_scripts(src_dir: Path) -> dict[str, dict]:
    out = {}
    for i in range(1, 18):
        fn = f"a{i:02d}.txt.json"
        d = json.loads((src_dir / fn).read_text(encoding="utf-8"))
        out[d["name"].lower()] = d
    return out


patch_scripts = load_scripts(PATCH_DIR)
data_scripts = load_scripts(DATA_DIR)
ordered_scripts = [f"a{i:02d}.txt" for i in range(1, 18)]

# 1. Generate per-script Chinese coverage report against base data.xp3
coverage_items = []
total_scenes_orig = 0
total_scenes_patch = 0
total_texts_orig = 0
total_texts_patch = 0
total_missing_cn = 0

for sname in ordered_scripts:
    ps_list = patch_scripts[sname]["scenes"]
    ds_list = data_scripts[sname]["scenes"]
    assert len(ps_list) == len(ds_list), f"Scene count mismatch in {sname}"
    t_orig = sum(len(sc.get("texts") or []) for sc in ds_list)
    t_patch = sum(len(sc.get("texts") or []) for sc in ps_list)
    miss_cn = 0
    for ps in ps_list:
        for t in ps.get("texts") or []:
            lang = t[2] if len(t) > 2 else []
            cn_arr = lang[2] if len(lang) > 2 and isinstance(lang[2], list) else None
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

# 2. Trace XRated=false reachability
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


def pick_nexts(sc_obj, cur_script: str):
    raw_nexts = sc_obj.get("nexts") or []
    has_adult_branch = any("checkAdult()" in (n.get("eval") or "") for n in raw_nexts)
    out = []
    for n in raw_nexts:
        ev = (n.get("eval") or "").strip()
        if has_adult_branch and "checkAdult()" in ev:
            continue
        # When XRated=false, the non-adult branch is unconditionally taken
        clean_ev = "" if has_adult_branch else ev
        out.append({"to": resolve_pair(n.get("storage", ""), n.get("target", ""), cur_script), "eval": clean_ev})
    return out


reachable = set()
stack = [("a01.txt", entry_label_by_low["a01.txt"])]
while stack:
    node = stack.pop()
    if node[0] == "@end" or node in reachable:
        continue
    reachable.add(node)
    sname, sc = raw_by_low[node]
    for nxt in pick_nexts(sc, sname):
        stack.append(nxt["to"])
    for opt in sc.get("selects") or []:
        stack.append(resolve_pair(opt.get("storage", ""), opt.get("target", ""), sname))

all_keys = [(s, sc["label"].lower()) for s in ordered_scripts for sc in patch_scripts[s]["scenes"]]
excluded_r18 = [
    {"script": s, "label": l, "texts": len(raw_by_low[(s, l)][1].get("texts") or [])}
    for (s, l) in all_keys
    if (s, l) not in reachable
]

coverage_report = {
    "patchSource": r"I:\galgame\补丁\9-nine-九次九日九重色\unencrypted.xp3",
    "baseSource": r"G:\SteamLibrary\steamapps\common\nine_kokoiro\data.xp3",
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
(REPORTS / "coverage_report.json").write_text(
    json.dumps(coverage_report, ensure_ascii=False, indent=2), encoding="utf-8"
)

# 3. Assign deterministic node IDs n0..n{N-1}
ordered_active = []
for sname in ordered_scripts:
    for sc in patch_scripts[sname]["scenes"]:
        key = (sname, sc["label"].lower())
        if key in reachable:
            ordered_active.append((key, sname, sc))

scene_ids = {key: f"n{i}" for i, (key, _, _) in enumerate(ordered_active)}
entry_nodes = {sname: scene_ids[(sname, entry_label_by_low[sname])] for sname in ordered_scripts}

# 4. Image request collector
images = {}
requests = {}


def request(file: str, options=None) -> str:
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
    return re.sub(r"[２2３3ＡAＢB]+$", "", name or "")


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
        if cls in ("character", "character2"):
            # In 9-nine- KAGEnvCharacter, showmode==3 & disp==2 is authoritative for visible portraits;
            # posName may retain stale "消"/"消左"/"消右" from a previous exit when the character re-enters.
            if disp in (3, 4):
                continue
        ac = action_map(o)
        if ac.get("opacity", 255) == 0 or ac.get("visvalue", 100) == 0:
            continue
        clip_img = ((rd.get("clip") or {}).get("image") or "").lower()
        blurred = any(isinstance(r, list) and r and r[0] == "doBoxBlur" for r in (f.get("redraw") or []))
        x_val = ac["xpos"] if "xpos" in ac else XPOS_BY_POS.get(pos_name, 0)
        y_val = ac.get("ypos", 0)
        active.append({
            "name": name,
            "file": file,
            "options": f.get("options") or {},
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
    if not backs:
        backs = [o for o in active if o["class"] == "layer"]
    back = min(backs, key=lambda o: o["z"]) if backs else {"file": "black", "options": {}, "z": 999.0}
    bg_opts = dict(back["options"])
    if asi_active and back["file"].lower().startswith("sd_m01"):
        bg_opts["asi"] = 1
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


def parse_eval_list(evals) -> list:
    effects = []
    for item in evals or []:
        if isinstance(item, list) and len(item) >= 2:
            k, v = str(item[0]), item[1]
            if k == "f.bad_route_my":
                effects.append(["bad_route_my", "=", int(v)])
            elif k == "sf.titleBgSelect":
                effects.append(["titleBg", "=", int(v)])
        elif isinstance(item, str):
            s = item.replace(" ", "")
            if s.startswith("sf.cf_my="):
                effects.append(["clear_true", "=", int(s.split("=")[1])])
    return effects


def parse_choice_exp(exp: str, key: str, idx: int) -> list:
    effects = []
    for tok in [x.strip() for x in (exp or "").split(",") if x.strip()]:
        if tok == "f.likable_my++":
            effects.append(["likable_my", "+", 1])
        elif tok.startswith("f.select_my"):
            k, v = tok.split("=")
            effects.append([k[2:].strip(), "=", int(v)])
        elif tok.startswith("sf.loop_my="):
            effects.append(["loop_my", "=", int(tok.split("=")[1])])
    if not effects:
        effects.append([f"flavor_{key}", "=", idx])
    return effects


def parse_next_cond(cond: str):
    if not cond:
        return None
    s = cond.replace(" ", "")
    if s == "sf.loop_my==0":
        return ["loop_my", "==", 0]
    if s == "f.bad_route_my==1":
        return ["bad_route_my", "==", 1]
    if s == "f.likable_my<2":
        return ["likable_my", "<", 2]
    if s == "f.likable_my<4":
        return ["likable_my", "<", 4]
    m = re.fullmatch(r"f\.(select_my\d+)==(\d+)", s)
    if m:
        return [m.group(1), "==", int(m.group(2))]
    raise ValueError(f"Unrecognized condition: {cond}")


# 5. Compile active nodes
nodes = {}
frames_total = 0
choices_total = 0
warnings = []
maxsprites = 0
ops_nodes = []
omitted_movies = []
bgm_refs = set()

for key_pair, sname, sc in ordered_active:
    key = scene_ids[key_pair]
    texts = sc.get("texts") or []
    frames = []
    ops = []
    chap = CHAPTER_NAMES[sname]

    for line in sc.get("lines") or []:
        if isinstance(line, int):
            if line - 1 >= len(texts):
                warnings.append({"scene": key, "issue": "text index out of range", "line": line})
                continue
            t = texts[line - 1]
            lang = t[2] if len(t) > 2 and isinstance(t[2], list) else []
            cn_arr = lang[2] if len(lang) > 2 and isinstance(lang[2], list) else None
            if cn_arr is None:
                warnings.append({"scene": key, "issue": "missing cn array", "line": line})
                continue
            cn_disp = (cn_arr[0] if len(cn_arr) > 0 and cn_arr[0] else "") or ""
            jp_spk = (t[0] or "") if len(t) > 0 else ""
            speaker = normalize_speaker(cn_disp or jp_spk)
            raw_txt = (cn_arr[1] if len(cn_arr) > 1 and cn_arr[1] else "") or ""
            text = normalize_dialogue(raw_txt)
            env = t[5] if len(t) > 5 and isinstance(t[5], dict) else {}
            for item in env.get("data") or []:
                if isinstance(item, list) and len(item) >= 3 and item[1] == "bgm" and isinstance(item[2], dict):
                    rep = item[2].get("replay") or {}
                    if rep.get("filename"):
                        bgm_refs.add(rep["filename"].lower())
            a = art(env)
            maxsprites = max(maxsprites, len(a["sprites"]))
            frames.append({
                "speaker": speaker,
                "text": text,
                "art": a,
                "chapter": chap,
            })
            frames_total += 1
        elif isinstance(line, list) and len(line) >= 3 and line[0] == "envupdate":
            upd = line[2]
            if isinstance(upd, list):
                for u in upd:
                    if isinstance(u, dict) and u.get("name") == "foremovie" and u.get("showmode") == 1:
                        mfile = ((u.get("redraw") or {}).get("imageFile") or {}).get("file") or ""
                        if mfile.lower() == "nine_op.mpg":
                            ops.append(len(frames))
                            frames.append({"kind": "op"})
                        elif mfile:
                            omitted_movies.append({"scene": key, "script": sname, "file": mfile, "atFrame": len(frames)})

    if ops:
        ops_nodes.append({"node": key, "script": sname, "at": ops})

    choices = []
    for opt in sc.get("selects") or []:
        lang = opt.get("language") or []
        cn_obj = lang[2] if len(lang) > 2 and isinstance(lang[2], dict) else {}
        label = (cn_obj.get("text") or opt.get("text") or "").strip()
        st, tg = resolve_pair(opt.get("storage", ""), opt.get("target", ""), sname)
        to_id = "@end" if st == "@end" else scene_ids[(st, tg)]
        choices.append({
            "text": label,
            "to": to_id,
            "effects": parse_choice_exp(opt.get("exp") or "", key, len(choices)),
        })
        choices_total += 1

    nexts = []
    seen_edges = set()
    for n in pick_nexts(sc, sname):
        pair = n["to"]
        to_id = "@end" if pair[0] == "@end" else scene_ids[pair]
        cond = parse_next_cond(n["eval"])
        sig = (to_id, compact(cond))
        if sig in seen_edges:
            continue
        seen_edges.add(sig)
        nexts.append({"to": to_id, "when": cond})

    complete = []
    if any(n["to"] == "@end" for n in nexts):
        if sname == "a10.txt":
            complete = ["loop1"]
        elif sname == "a17.txt":
            complete = ["true"]

    node_effects = parse_eval_list(sc.get("preevals")) + parse_eval_list(sc.get("postevals"))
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

# 6. Chapter directory list (17 episodes in order)
chapters = []
for sname in ordered_scripts:
    nid = entry_nodes[sname]
    first_frame_txt = ""
    raw_f = json.loads((OUT / f"{nid}.json").read_text(encoding="utf-8"))
    for fr in raw_f:
        if fr.get("text"):
            first_frame_txt = fr["text"][:28]
            break
    chapters.append({
        "id": sname[:-4],
        "script": sname,
        "title": CHAPTER_NAMES[sname],
        "node": nid,
        "preview": first_frame_txt,
    })

graph = {
    "version": 1,
    "start": entry_nodes["a01.txt"],
    "endings": [
        {"id": "loop1", "name": "一周目 · 轮回终点", "description": "初周目宿命线，解锁「从头来过」与二周目选项"},
        {"id": "true", "name": "九條都 · 真结局", "description": "二周目达成九條都路线最终结局"},
    ],
    "chapters": chapters,
    "nodes": nodes,
    "migrations": {},
}

(OUT / "graph.json").write_text(json.dumps(graph, ensure_ascii=False, indent=2), encoding="utf-8")
(OUT / "image-requests.json").write_text(json.dumps(images, ensure_ascii=False, indent=2), encoding="utf-8")

compile_report = {
    "scriptsCompiled": len(ordered_scripts),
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
(REPORTS / "story-compile-report.json").write_text(
    json.dumps(compile_report, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(compile_report, ensure_ascii=False, indent=2))
