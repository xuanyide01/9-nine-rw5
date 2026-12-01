"""Scaffold standalone watch ports (tools, src, tests, configs) for 9-nine- Ep2 (Sorairo), Ep3 (Haruiro), Ep4 (Yukiiro)."""
import json
import shutil
from pathlib import Path

EP1_ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")

EPISODES = [
    {
        "key": "ep2",
        "slug": "nine-sorairo-rw5",
        "pkg": "com.antigravity.nine_sorairo.rw5",
        "prefix": "nine_sorairo_rw5_",
        "logTag": "NINE_SORAIRO_RW5",
        "vvdName": "NineSorairoRW5",
        "serialPort": 5582,
        "grpcPort": 8582,
        "debugPort": 10082,
        "controlPort": 43201,
        "name": "9-nine- 天色天歌天籁音",
        "enTitle": "9 -Nine-:Episode 2",
        "heroine": "新海天",
        "gameRoot": r"G:\SteamLibrary\steamapps\common\9-nine-Episode 2",
        "patchRoot": r"I:\galgame\补丁\9-nine-天色天歌天籁音",
        "startScript": "b01.txt",
        "loopScript": "b18_2a.txt",
        "trueScript": "b21.txt",
        "loopVar": "loop_sr",
        "cfVar": "cf_sr",
        "bgCropsX": [155, 155, 240],
        "iconCrop": [290, 20, 330],
        "loopEndName": "一周目 · 轮回分支",
        "loopEndDesc": "接受她的分支，解锁主视觉 2 与「重新选择」",
        "trueEndName": "新海天 · 真结局",
        "trueEndDesc": "达成新海天路线最终结局",
        "trueEndDetail": "已解锁全部标题主视觉与章节内容",
        "loopEndDetail": "已解锁主视觉 2 与关键分支",
        "chapters": [
            ("b01.txt", "第01章"), ("b02.txt", "第02章"), ("b03.txt", "第03章"), ("b04.txt", "第04章"),
            ("b05a.txt", "第05章"), ("b06.txt", "第06章"), ("b07.txt", "第07章"), ("b08a.txt", "第08章"),
            ("b09.txt", "第09章"), ("b10a.txt", "第10章"), ("b11.txt", "第11章"), ("b12a.txt", "第12章"),
            ("b13.txt", "第13章"), ("b14.txt", "第14章"), ("b15a.txt", "第15章"), ("b16.txt", "第16章"),
            ("b17.txt", "第17章"), ("b18.txt", "第18章 · 分歧"), ("b19.txt", "第19章 · 天线"),
            ("b20.txt", "第20章 · 天线"), ("b21.txt", "第21章 · 尾声"),
        ],
    },
    {
        "key": "ep3",
        "slug": "nine-haruiro-rw5",
        "pkg": "com.antigravity.nine_haruiro.rw5",
        "prefix": "nine_haruiro_rw5_",
        "logTag": "NINE_HARUIRO_RW5",
        "vvdName": "NineHaruiroRW5",
        "serialPort": 5584,
        "grpcPort": 8584,
        "debugPort": 10084,
        "controlPort": 43202,
        "name": "9-nine- 春色春恋春熙风",
        "enTitle": "9 -Nine-:Episode 3",
        "heroine": "香坂春风",
        "gameRoot": r"G:\SteamLibrary\steamapps\common\9-nine-Episode 3",
        "patchRoot": r"I:\galgame\补丁\9-nine-春色春恋春熙风",
        "startScript": "c01a.txt",
        "loopScript": "c08b.txt",
        "trueScript": "c15.txt",
        "loopVar": "loop_hk",
        "cfVar": "cf_hk",
        "bgCropsX": [335, 335, 150],
        "iconCrop": [470, 30, 340],
        "loopEndName": "剧情回溯 · 中盘分支",
        "loopEndDesc": "回溯过去打倒伊莉丝，解锁主视觉 2",
        "trueEndName": "香坂春风 · 真结局",
        "trueEndDesc": "达成香坂春风路线最终结局",
        "trueEndDetail": "已解锁全部标题主视觉与章节内容",
        "loopEndDetail": "已解锁主视觉 2",
        "chapters": [
            ("c01a.txt", "第01章"), ("c02a.txt", "第02章"), ("c03a.txt", "第03章"), ("c04a.txt", "第04章"),
            ("c05a.txt", "第05章"), ("c06a.txt", "第06章"), ("c07a.txt", "第07章"), ("c08a.txt", "第08章 · 转折"),
            ("c09.txt", "第09章 · 逆转"), ("c10a.txt", "第10章"), ("c11a1.txt", "第11章 · 决战"),
            ("c12a.txt", "第12章 · 春风线"), ("c13a.txt", "第13章 · 春风线"), ("c14a.txt", "第14章 · 春风线"),
            ("c15.txt", "第15章 · 尾声"),
        ],
    },
    {
        "key": "ep4",
        "slug": "nine-yukiiro-rw5",
        "pkg": "com.antigravity.nine_yukiiro.rw5",
        "prefix": "nine_yukiiro_rw5_",
        "logTag": "NINE_YUKIIRO_RW5",
        "vvdName": "NineYukiiroRW5",
        "serialPort": 5586,
        "grpcPort": 8586,
        "debugPort": 10086,
        "controlPort": 43203,
        "name": "9-nine- 雪色雪花雪之痕",
        "enTitle": "9 -Nine-:Episode 4",
        "heroine": "结城希亚",
        "gameRoot": r"G:\SteamLibrary\steamapps\common\9-nine-Episode 4",
        "patchRoot": r"I:\galgame\补丁\9-nine-雪色雪花雪之痕",
        "startScript": "d01.txt",
        "loopScript": "d14.txt",
        "trueScript": "d23.txt",
        "loopVar": "loop_na",
        "cfVar": "cf_na",
        "bgCropsX": [338, 338, 90],
        "iconCrop": [490, 25, 320],
        "loopEndName": "分枝观测 · 中盘分支",
        "loopEndDesc": "跨越绝望节点，解锁主视觉 2",
        "trueEndName": "结城希亚 · 真结局",
        "trueEndDesc": "达成结城希亚路线最终结局",
        "trueEndDetail": "已解锁全部标题主视觉与章节内容",
        "loopEndDetail": "已解锁主视觉 2",
        "chapters": [
            ("d01.txt", "第01章"), ("d02_1.txt", "第02章 · 分枝观测"), ("d03.txt", "第03章"),
            ("d04a.txt", "第04章"), ("d05a.txt", "第05章"), ("d06a.txt", "第06章"),
            ("d07a.txt", "第07章"), ("d08a.txt", "第08章"), ("d09a.txt", "第09章"),
            ("d10a.txt", "第10章"), ("d11a.txt", "第11章"), ("d12a.txt", "第12章"),
            ("d13.txt", "第13章 · 决裂"), ("d14.txt", "第14章 · 觉醒"), ("d15.txt", "第15章"),
            ("d16.txt", "第16章"), ("d17.txt", "第17章"), ("d18.txt", "第18章"),
            ("d19.txt", "第19章"), ("d20_0.txt", "第20章 · 全分枝汇流"),
            ("d21a.txt", "第21章 · 终章前奏"), ("d22.txt", "第22章 · 终章"), ("d23.txt", "第23章 · 尾声"),
        ],
    },
]

STORY_TEXT_PY = r'''"""Normalize 9-nine- SCN Chinese patch text: fix patch mistranslations, Zhuyin leaks, inline tags, and PC line breaks."""
import re

FULLWIDTH_ALNUM = str.maketrans(
    "０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
)

INLINE_TAG_RE = re.compile(r"%[^;]*;")

PATCH_FIXES = (
    ("用户", "使用者"),
    ("世界的文本", "世界的文字"),
    ("扭曲的文本", "扭曲的文字"),
    ("三级年生", "三年级生"),
    ("香阪", "香坂"),
    ("ㄒㄧㄤㄅㄢˇㄔㄨㄣㄈㄥ", "xiāngbǎn chūnfēng"),
    ("ㄐㄧㄝˊㄔㄥˊㄒㄧㄧㄚˇ", "jiéchéng xīyǎ"),
    ("ㄒㄧㄤㄅㄢˇ", "xiāngbǎn"),
    ("ㄔㄨㄣㄈㄥ", "chūnfēng"),
    ("ㄐㄧㄝˊㄔㄥˊ", "jiéchéng"),
    ("ㄒㄧㄧㄚˇ", "xīyǎ"),
    ("ㄒㄧㄧㄚ", "xīyǎ"),
    # Missed raw-JP lines inside Ep3 / Ep4 Chinese patch slot
    ("「そ、そんな……、どうして……」", "「怎、怎么会……为什么……」"),
    ("「それは私が預かるわ」", "「那个就由我保管了」"),
    ("店内に入り、案内してもらった席につく。", "走进店内，在店员的引导下入座。"),
)

SPEAKER_FIXES = {
    "ㄔㄨㄣㄈㄥ": "chūnfēng",
    "ㄒㄧㄧㄚ": "xīyǎ",
    "ソフィーティア": "苏菲堤雅",
    "・ソフィーティア": "・苏菲堤雅",
    "春風": "春风",
    "希亜": "希亚",
    "都の祖父": "都的祖父",
    "狂った男子生徒": "发狂的男学生",
    "CN河本": "河本",
    "イーリス": "伊莉丝",
    "レナ": "蕾娜",
    "レナ２号": "蕾娜2号",
    "希亜・蓮夜": "希亚・莲夜",
    "希亜・春風・蓮夜": "希亚・春风・莲夜",
    "翔・希亜": "翔・希亚",
    "翔・レナ": "翔・蕾娜",
    "女生徒": "女学生",
    "暴走した男": "暴走的男人",
    "暴走した女": "暴走的女人",
    "感染した学生": "被感染的学生",
    "感染したサラリーマン": "被感染的上班族",
    "感染した女学生": "被感染的女学生",
}

ASCII_WORD_END = re.compile(r"[A-Za-z0-9]$")
ASCII_WORD_START = re.compile(r"^[A-Za-z0-9]")


def normalize_speaker(speaker: str) -> str:
    s = (speaker or "").replace("\u3000", "").strip()
    if s.startswith("CN") and len(s) > 2:
        s = s[2:].strip()
    return SPEAKER_FIXES.get(s, s)


def normalize_dialogue(text: str) -> str:
    s = (
        (text or "")
        .replace("\\n", "\n")
        .replace("\\%", "%")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\u00a0", " ")
        .replace("\ufffd", "…")
        .strip("\ufeff\u200b\n")
    )
    s = INLINE_TAG_RE.sub("", s)
    for bad, good in PATCH_FIXES:
        s = s.replace(bad, good)
    s = s.translate(FULLWIDTH_ALNUM)

    parts = [seg.strip(" \t\u3000") for seg in s.split("\n")]
    parts = [p for p in parts if p]
    if not parts:
        return ""
    out = parts[0]
    for nxt in parts[1:]:
        if out.endswith(("」", "』")) and nxt.startswith(("「", "『", "（")):
            out += "\n" + nxt
        elif ASCII_WORD_END.search(out) and ASCII_WORD_START.search(nxt):
            out += " " + nxt
        else:
            out += nxt
    out = out.replace("\u3000", " ")
    out = re.sub(r" {2,}", " ", out)
    return out.strip()
'''

PREPARE_STORY_PY = r'''"""Compile 9-nine- episode (XRated=false, Simplified Chinese patch) into converted/graph.json, n*.json, image-requests.json, and coverage_report.json."""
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

FULLSCREEN_LAYER_RE = re.compile(r"^(?:bg\d|large_bg\d|ev\d|large_ev\d|sd_[a-z]\d)", re.I)

BLOCK_LABELS = {
    "so01": "苏菲空间 · 分枝观测",
    "my01": "都的分枝 · 一切的起源",
    "my17": "都的分枝 · 犯人的自杀",
    "sr06": "天的分枝 · 瓦尔哈拉结社成立",
    "sr21": "天的分枝 · 别忘了喔",
    "hk10": "春风的分枝 · 决行",
    "hk11": "春风的分枝 · 觉醒 决胜负",
    "hk14": "春风的分枝 · 不是一个人",
    "na01": "希亚的分枝 · 再度从此开始",
    "na09": "希亚的分枝 · 和另一半迎接的早晨",
}

EXBUTTON_LABELS = {
    "line_a1": "第 1 个分枝线的伊莉丝",
    "line_b1": "第 2 个分枝线的伊莉丝",
    "line_c1": "第 3 个分枝线的伊莉丝",
    "line_d1": "第 4 个分枝线的伊莉丝",
}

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
    m = re.match(r"^([a-z]\d+)", sc_name.lower())
    if m:
        prefix_to_chap[m.group(1)] = title
    chapter_by_script[sc_name.lower()] = title

def chapter_for_script(sname: str) -> str:
    low = sname.lower()
    if low in chapter_by_script:
        return chapter_by_script[low]
    m = re.match(r"^([a-z]\d+)", low)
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

def pick_nexts(sc_obj, cur_script: str):
    raw_nexts = sc_obj.get("nexts") or []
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
        active.append({
            "name": name,
            "file": file,
            "options": opts,
            "class": cls,
            "position": pos_name,
            "action": ac,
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

    sprites = []
    for o in sorted(active, key=lambda o: (-o["z"], o["order"])):
        if o["class"] not in ("character", "character2") or o["z"] > back["z"]:
            continue
        ac = o["action"]
        a = request(o["file"], o["options"])
        x_val = ac["xpos"] if "xpos" in ac else XPOS_BY_POS.get(o["position"], 0)
        sprites.append({
            "asset": a,
            "position": o["position"],
            "x": x_val,
            "y": ac.get("ypos", 0),
            "zx": ac.get("zoomx", 100),
            "zy": ac.get("zoomy", 100),
            "z": o["z"],
            "opacity": ac.get("opacity", 255),
        })
    return {"background": bg, "sprites": sprites}

LOOP_VAR = CFG["loopVar"]
CF_VAR = CFG["cfVar"]

def parse_assign_expr(expr: str) -> list:
    effects = []
    s = (expr or "").replace(" ", "")
    if not s:
        return effects
    # Handle chained assignments e.g. f.D02_branch_1=f.D02_branch_2=f.D02_branch_3=false or sf.loop_na=sf.titleBgSelect=1
    if s.count("=") >= 2 and "," not in s:
        parts = s.split("=")
        raw_val = parts[-1]
        val = 1 if raw_val == "true" else 0 if raw_val == "false" else int(raw_val)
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
        return effects

    for tok in [x.strip() for x in expr.split(",") if x.strip()]:
        t = tok.replace(" ", "")
        if t.endswith("++") and t.startswith("f."):
            effects.append([t[2:-2], "+", 1])
        elif "=" in t:
            lhs, rhs = t.split("=", 1)
            val = 1 if rhs == "true" else 0 if rhs == "false" else int(rhs)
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

for key_pair, sname, sc in ordered_active:
    key = scene_ids[key_pair]
    texts = sc.get("texts") or []
    frames = []
    ops = []
    chap = chapter_for_script(sname)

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
            frames.append({"speaker": speaker, "text": text, "art": a, "chapter": chap})
            frames_total += 1
        elif isinstance(line, list) and len(line) >= 3 and line[0] == "envupdate":
            for u in (line[2] or []):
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
        if opt.get("enabled") == "0":
            continue
        lang = opt.get("language") or []
        cn_obj = lang[2] if len(lang) > 2 and isinstance(lang[2], dict) else {}
        label = (cn_obj.get("text") or opt.get("text") or "").strip()
        if not label and opt.get("block"):
            label = BLOCK_LABELS.get(opt["block"], opt["block"])
        if not label and opt.get("exbutton"):
            label = EXBUTTON_LABELS.get(opt["exbutton"], opt["exbutton"])
        label = normalize_dialogue(label)
        st, tg = resolve_pair(opt.get("storage", ""), opt.get("target", ""), sname)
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
    if any(ef[0] == "clear_true" and ef[2] == 1 for ef in node_effects) or any(n["to"] == "@end" for n in nexts):
        if "true" not in complete:
            complete.append("true")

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
        {"id": "loop1", "name": CFG["loopEndName"], "description": CFG["loopEndDesc"]},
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
'''

PREPARE_UI_PY = r'''"""Build authentic 9-nine- watch UI assets & 192x192 circular icon from episode data.xp3 assets."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "episode.json").read_text("utf-8"))
EXT = ROOT / "probe" / "extracted"
UIPSD = ROOT / "probe" / "uipsd_decoded"
UI_DEST = ROOT / "src" / "common" / "ui"
UI_DEST.mkdir(parents=True, exist_ok=True)
(ROOT / "converted").mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)

for old in UI_DEST.rglob("*"):
    if old.is_file():
        old.unlink()

assets = []

def record(aid: str, src_desc: str, out_p: Path, note: str = ""):
    im = Image.open(out_p)
    assets.append({
        "id": aid, "source": src_desc,
        "path": "/" + out_p.relative_to(ROOT / "src").as_posix(),
        "width": im.width, "height": im.height, "mode": im.mode,
        "bytes": out_p.stat().st_size, "note": note,
    })

crop_w = round(720 * 432 / 514)  # 605
for idx, fname in enumerate(["title_bg.png", "title_bg2.png", "title_bg3.png"], start=1):
    src_p = EXT / "data" / "image" / fname
    im = Image.open(src_p).convert("RGB")
    x0 = max(0, min(1280 - crop_w, CFG["bgCropsX"][idx - 1]))
    cropped = im.crop((x0, 0, x0 + crop_w, 720)).resize((432, 514), Image.Resampling.LANCZOS)
    out_p = UI_DEST / f"title-bg{idx}.jpg"
    cropped.save(out_p, format="JPEG", optimize=True, quality=80, subsampling=2)
    record(f"title-bg{idx}", f"data.xp3:image/{fname}", out_p, "9-nine- 标题主视觉 (HD)")

tj = json.loads((UIPSD / "title.json").read_text("utf-8"))
layer_by_name = {lyr.get("name", ""): str(lyr.get("layer_id")) for lyr in tj.get("layers", [])}

logo_lid = layer_by_name["@logo/lay"]
logo_im = Image.open(UIPSD / "title" / f"{logo_lid}.png").convert("RGBA")
if logo_im.getbbox():
    logo_im = logo_im.crop(logo_im.getbbox())
lw = max(1, round(logo_im.width * 230 / logo_im.height))
logo_out = UI_DEST / "title-logo.png"
logo_im.resize((lw, 230), Image.Resampling.LANCZOS).quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
    logo_out, format="PNG", optimize=True, compress_level=9
)
record("title-logo", f"data.xp3:uipsd/title.pimg#{logo_lid}", logo_out, "原作 9-nine- 竖排标题 Logo")

for bid, lname, lbl in [
    ("btn-new", "@New Game_off", "New Game"),
    ("btn-load", "@Load Game_off", "Load Game"),
    ("btn-config", "@Config_off", "Config"),
    ("btn-gallery", "@Gallery_off", "Gallery"),
    ("btn-end", "@End Game_off", "End Game"),
]:
    lid = layer_by_name[lname]
    bim = Image.open(UIPSD / "title" / f"{lid}.png").convert("RGBA")
    if bim.getbbox():
        bim = bim.crop(bim.getbbox())
    bim = bim.crop((0, 0, min(240, bim.width), bim.height)).resize((188, 36), Image.Resampling.LANCZOS)
    bout = UI_DEST / f"{bid}.png"
    bim.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(bout, format="PNG", optimize=True, compress_level=9)
    record(bid, f"data.xp3:uipsd/title.pimg#{lid} ({lbl})", bout, f"原作标题按钮 {lbl}")

for sname in ("select_normal", "select_over"):
    sim = Image.open(EXT / "data" / "main" / f"{sname}.png").convert("RGBA")
    if sim.getbbox():
        sim = sim.crop(sim.getbbox())
    sout = UI_DEST / f"{sname.replace('_', '-')}.png"
    sim.resize((392, 50), Image.Resampling.LANCZOS).quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
        sout, format="PNG", optimize=True, compress_level=9
    )
    record(sname.replace("_", "-"), f"data.xp3:main/{sname}.png", sout, "原作选项条底图")

mj = json.loads((UIPSD / "message_cn.json").read_text("utf-8"))
np_lid = next(str(l["layer_id"]) for l in mj.get("layers", []) if l.get("name") == "@frame1_name_lay")
np_im = Image.open(UIPSD / "message_cn" / f"{np_lid}.png").convert("RGBA")
if np_im.getbbox():
    np_im = np_im.crop(np_im.getbbox())
np_out = UI_DEST / "nameplate.png"
np_im.resize((148, 28), Image.Resampling.LANCZOS).quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
    np_out, format="PNG", optimize=True, compress_level=9
)
record("nameplate", f"data.xp3:uipsd/cn/message_cn.pimg#{np_lid}", np_out, "原作对话角色铭牌")

cg_im = Image.open(EXT / "data" / "main" / "clickglyph.png").convert("RGBA")
cg_out = UI_DEST / "clickglyph.png"
cg_im.crop((0, 0, cg_im.width, cg_im.width)).resize((20, 20), Image.Resampling.LANCZOS).save(cg_out, format="PNG", optimize=True)
record("clickglyph", "data.xp3:main/clickglyph.png (frame 0)", cg_out, "原作翻页提示光标")

# 192x192 circular heroine icon
tbg = Image.open(EXT / "data" / "image" / "title_bg.png").convert("RGBA")
ix, iy, isz = CFG["iconCrop"]
face_crop = tbg.crop((ix, iy, ix + isz, iy + isz)).resize((192, 192), Image.Resampling.LANCZOS)
mask = Image.new("L", (192, 192), 0)
ImageDraw.Draw(mask).ellipse((4, 4, 188, 188), fill=255)
icon_rgba = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
icon_rgba.paste(face_crop, (0, 0), mask=mask)
ImageDraw.Draw(icon_rgba).ellipse((4, 4, 188, 188), outline=(139, 224, 254, 240), width=4)
icon_out = ROOT / "src" / "common" / "logo.png"
icon_rgba.save(icon_out, format="PNG", optimize=True)
record("app-logo", f"data.xp3:image/title_bg.png ({CFG['heroine']} circle)", icon_out, "192x192 RGBA 圆形应用图标")

ui_meta = {"assets": assets, "totalBytes": sum(a["bytes"] for a in assets)}
(ROOT / "converted" / "ui-assets.json").write_text(json.dumps(ui_meta, ensure_ascii=False, indent=2), "utf-8")
(ROOT / "reports" / "stop1" / "ui.json").write_text(json.dumps(ui_meta, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps({"assetCount": len(assets), "totalBytes": ui_meta["totalBytes"], "logoWidth": lw}, indent=2))
'''

PREPARE_IMAGES_PY = r'''"""Build watch-sized base images (BG, EV CG, SD CG, portrait bodies & face patches) and gallery."""
import hashlib
import io
import json
import os
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
REQUESTS = json.loads((ROOT / "converted" / "image-requests.json").read_text("utf-8"))
PORTRAIT_PLAN = json.loads((ROOT / "reports" / "stop1" / "portrait-plan.json").read_text("utf-8"))
DEC_TXT = ROOT / "probe" / "decoded_text"
TLG_OUT = ROOT / "probe" / "decoded_tlg"

DEST = ROOT / "src" / "common" / "images"
DEST.mkdir(parents=True, exist_ok=True)
(ROOT / "converted").mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)

for old in DEST.rglob("*"):
    if old.is_file():
        old.unlink()
backup_atlas = ROOT / "reports" / "stop1" / "image-map-before-atlas.json"
if backup_atlas.exists():
    backup_atlas.unlink()

JPEG_QUALITY = int(os.environ.get("NINE_JPEG_QUALITY", "80"))
JPEG_SUBSAMPLING = int(os.environ.get("NINE_JPEG_SUBSAMPLING", "2"))
PORTRAIT_COLORS = int(os.environ.get("NINE_PORTRAIT_COLORS", "256"))

static_pngs: dict[str, tuple[str, Path]] = {}
for label, folder in (("data", ROOT / "probe" / "extracted" / "data"), ("evimage", ROOT / "probe" / "extracted" / "evimage")):
    for p in sorted(folder.rglob("*.png")):
        static_pngs[p.stem.lower()] = (f"{label}:{p.relative_to(folder).as_posix()}", p)

asi_sheet_path = TLG_OUT / "evimage" / "sd_m01_asi.png"
asi_sheet = Image.open(asi_sheet_path).convert("RGBA") if asi_sheet_path.exists() else None
if asi_sheet is None:
    for cand in sorted((ROOT / "probe" / "extracted" / "evimage").rglob("sd_m01_asi1.png")):
        asi_sheet = Image.open(cand).convert("RGBA")
        break

non_adult_map = {}
mp = DEC_TXT / "data/main/imagenamemap.txt"
if mp.exists():
    for raw in mp.read_text("utf-8").splitlines():
        s = raw.split("#")[0].strip()
        if not s:
            continue
        cols = [c.strip() for c in s.split("\t") if c.strip()]
        if len(cols) >= 3 and any(k in cols[2] for k in ("!checkAdult()", "!SystemConfig.XRated")):
            non_adult_map[cols[0].lower()] = cols[1]

img_cache: dict[str, Image.Image] = {}

def opened(path: Path) -> Image.Image:
    k = str(path)
    if k not in img_cache:
        if len(img_cache) > 160:
            img_cache.clear()
        img_cache[k] = Image.open(path).convert("RGBA")
    return img_cache[k]

def composite_layers(canvas_size: tuple[int, int], layers: list[dict]) -> Image.Image:
    canvas = Image.new("RGBA", canvas_size)
    for lyr in layers:
        canvas.alpha_composite(opened(Path(lyr["png"])), (int(lyr["left"]), int(lyr["top"])))
    return canvas

def render_portrait(aid: str):
    plan = PORTRAIT_PLAN[aid]
    cw, ch = plan["canvasW"], plan["canvasH"]
    body_layers, face_layers = plan["bodyLayers"], plan["faceLayers"]
    full = composite_layers((cw, ch), body_layers + face_layers)
    body = composite_layers((cw, ch), body_layers)
    alpha_box = full.getbbox() or (0, 0, cw, ch)
    if plan["isMascot"]:
        box = alpha_box
        target_h = 156
    else:
        crop_h = min(alpha_box[3] - alpha_box[1], 540)
        box = (alpha_box[0], alpha_box[1], alpha_box[2], alpha_box[1] + crop_h)
        target_h = 243
    full_crop, body_crop = full.crop(box), body.crop(box)
    w = min(432, max(1, round(full_crop.width * target_h / full_crop.height)))
    full_rs = full_crop.resize((w, target_h), Image.Resampling.LANCZOS)
    body_rs = body_crop.resize((w, target_h), Image.Resampling.LANCZOS)
    if not face_layers:
        return full_rs, None, None, list(box)
    diff = ImageChops.difference(full_rs, body_rs)
    bands = diff.split()
    mask = bands[0]
    for b in bands[1:]:
        mask = ImageChops.lighter(mask, b)
    patchbox = mask.getbbox()
    return body_rs, (full_rs.crop(patchbox) if patchbox else None), patchbox, list(box)

def render_static(file: str, options: dict | None = None):
    low = file.lower()
    if low in non_adult_map:
        low = non_adult_map[low].lower()
    if low.startswith("mv") and ("ev" + low[2:]) in static_pngs:
        low = "ev" + low[2:]
    if low == "black":
        return Image.new("RGBA", (1280, 720), (0, 0, 0, 255)), {"source": "solid black"}
    if low == "white":
        return Image.new("RGBA", (1280, 720), (255, 255, 255, 255)), {"source": "solid white"}
    if low == "red":
        return Image.new("RGBA", (1280, 720), (185, 14, 22, 255)), {"source": "solid red"}
    if "color,0x" in low:
        hex_col = low.split("color,0x", 1)[1].split(",", 1)[0][:6]
        r, g, b = int(hex_col[0:2], 16), int(hex_col[2:4], 16), int(hex_col[4:6], 16)
        return Image.new("RGBA", (1280, 720), (r, g, b, 255)), {"source": f"solid 0x{hex_col}"}
    if low.startswith("ev301") and low not in static_pngs and "bg009c" in static_pngs:
        src_tag, p = static_pngs["bg009c"]
        return opened(p).copy(), {"source": f"{src_tag} (steam omitted {file})"}
    if low not in static_pngs:
        raise ValueError(f"Unresolved static resource: {file}")
    src_tag, p = static_pngs[low]
    im = opened(p).copy()
    asi_mode = (options or {}).get("asi")
    if asi_mode and asi_sheet is not None and low.startswith("sd_m01"):
        y0 = 0 if int(asi_mode) == 1 else (720 if asi_sheet.height >= 1440 else 0)
        if asi_sheet.height >= y0 + 720 and asi_sheet.width >= 1280:
            im.alpha_composite(asi_sheet.crop((0, y0, 1280, y0 + 720)), (0, 0))
    return im, {"source": src_tag}

byhash: dict[str, str] = {}
next_serial = 0
bytes_total = 0

def store(im: Image.Image, fmt: str) -> str:
    global next_serial, bytes_total
    if fmt == "PNG" and PORTRAIT_COLORS > 0:
        im = im.quantize(colors=PORTRAIT_COLORS, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    b = io.BytesIO()
    if fmt == "JPEG":
        im.save(b, format="JPEG", optimize=True, quality=JPEG_QUALITY, subsampling=JPEG_SUBSAMPLING)
    else:
        im.save(b, format="PNG", optimize=True, compress_level=9)
    raw = b.getvalue()
    h = hashlib.sha256(raw).hexdigest()
    if h not in byhash:
        n = next_serial
        next_serial += 1
        rel = f"{n // 48:02d}/{n % 48:02d}" + (".png" if fmt == "PNG" else ".jpg")
        out_p = DEST / rel
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_bytes(raw)
        byhash[h] = rel
        bytes_total += len(raw)
    return "/common/images/" + byhash[h]

def static_to_jpeg(im: Image.Image, bg_color=(0, 0, 0)) -> Image.Image:
    im.thumbnail((432, 286), Image.Resampling.LANCZOS)
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    back = Image.new("RGB", im.size, bg_color)
    back.paste(im, mask=im.getchannel("A"))
    return back

mapping = {}
failures = []
max_patch_w = max_patch_h = 0

for aid, req in REQUESTS.items():
    try:
        isportrait = req["file"].lower().endswith(".stand")
        if isportrait:
            im, patch, patchbox, box = render_portrait(aid)
            fmt = "PNG"
            detail = {"source": "stand composition", "crop": box}
            if patch is not None:
                max_patch_w = max(max_patch_w, patch.width)
                max_patch_h = max(max_patch_h, patch.height)
                detail["patch"] = store(patch, "PNG")
                detail["patchRect"] = [patchbox[0], patchbox[1], patch.width, patch.height]
        else:
            im, detail = render_static(req["file"], req.get("options"))
            bg_color = (255, 255, 255) if req["file"].lower() == "white" else (0, 0, 0)
            im = static_to_jpeg(im, bg_color)
            fmt = "JPEG"
        mapping[aid] = {"src": store(im, fmt), "width": im.width, "height": im.height, "portrait": isportrait, "original": req, **detail}
    except Exception as err:
        failures.append({"asset": aid, "request": req, "error": str(err)})

src_by_file = {v["original"]["file"].lower(): v["src"] for v in mapping.values() if not v["portrait"]}
gallery_groups = []
skipped_r18_gallery = []

for csv_rel, default_sec in (("data/main/cglist.csv", "part1"), ("data/main/sdcglist.csv", "sd")):
    section = default_sec
    for ln in (DEC_TXT / csv_rel).read_text("utf-8").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith(":,"):
            section = s.split(",")[1].strip() or default_sec
            continue
        parts = [x.strip(' "\t') for x in s.split(",") if x.strip(' "\t')]
        if len(parts) < 2:
            continue
        thumb = parts[0]
        variants = []
        seen_src = set()
        for raw_item in parts[1:]:
            if "|" in raw_item:
                cg_name, asi_tag = raw_item.split("|", 1)
                low_cg = non_adult_map.get(cg_name.lower(), cg_name).lower()
                if low_cg not in static_pngs:
                    skipped_r18_gallery.append(cg_name)
                    continue
                im, _ = render_static(cg_name, {"asi": 1 if asi_tag.endswith("1") else 2})
                src = store(static_to_jpeg(im), "JPEG")
            else:
                cg_name = non_adult_map.get(raw_item.lower(), raw_item)
                if cg_name.lower() not in static_pngs:
                    skipped_r18_gallery.append(raw_item)
                    continue
                src = src_by_file.get(cg_name.lower())
                if not src:
                    im, _ = render_static(cg_name, {})
                    src = store(static_to_jpeg(im), "JPEG")
            if src not in seen_src:
                seen_src.add(src)
                variants.append({"name": cg_name, "src": src})
        if variants:
            gallery_groups.append({"id": thumb.removeprefix("thum_").lower(), "thumb": thumb, "section": section, "variants": variants})

(ROOT / "converted" / "image-map.json").write_text(json.dumps(mapping, ensure_ascii=False, separators=(",", ":")), "utf-8")
(ROOT / "reports" / "stop1" / "image-failures.json").write_text(json.dumps(failures, ensure_ascii=False, indent=2), "utf-8")
(ROOT / "converted" / "gallery.json").write_text(json.dumps(gallery_groups, ensure_ascii=False, indent=2), "utf-8")
compact_gallery = [{"id": g["id"], "section": g["section"], "variants": [x["src"] for x in g["variants"]]} for g in gallery_groups]
(ROOT / "src" / "common" / "gallery.txt").write_text(json.dumps(compact_gallery, ensure_ascii=False, separators=(",", ":")), "utf-8")

report = {
    "requested": len(REQUESTS), "mapped": len(mapping), "uniqueFilesBeforeAtlas": len(byhash),
    "imageBytesBeforeAtlas": bytes_total, "unresolved": len(failures),
    "galleryGroups": len(gallery_groups), "galleryVariants": sum(len(g["variants"]) for g in gallery_groups),
    "skippedNonBaseGalleryItems": skipped_r18_gallery,
    "maxPatchSize": [max_patch_w, max_patch_h], "jpegQuality": JPEG_QUALITY, "portraitColors": PORTRAIT_COLORS,
}
(ROOT / "reports" / "stop1" / "images.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
if failures:
    raise SystemExit(2)
'''

ENGINE_JS = r'''// Bounded 9-nine- reader state machine (XRated=false): persistent progression, branch conditions, stable node IDs.
const PERSISTENT_KEYS = { loop1: true, clear_true: true, titleBg: true };

function copyState(s) {
  const out = {
    format: s.format,
    node: s.node,
    index: s.index,
    flag: Object.assign({}, s.flag),
    progress: Object.assign({}, s.progress),
  };
  if (s.progression !== undefined) out.progression = s.progression;
  if (s.preview !== undefined) out.preview = s.preview;
  return out;
}

function create(graph, progress) {
  return {
    format: 1,
    node: graph.start,
    index: 0,
    flag: {},
    progress: Object.assign({}, progress || {}),
    history: [],
  };
}

function checkpoint(state) {
  return copyState(state);
}

function restore(graph, saved) {
  if (!saved || saved.format !== 1 || !saved.flag || typeof saved.flag !== 'object') {
    throw Error('存档数据不匹配');
  }
  let node = saved.node;
  if (!graph.nodes[node] && graph.migrations && graph.migrations[node]) {
    node = graph.migrations[node];
  }
  if (!graph.nodes[node] || !Number.isInteger(saved.index) || saved.index < 0 || saved.index > graph.nodes[node].count) {
    throw Error('存档数据不匹配');
  }
  const out = copyState(saved);
  out.node = node;
  out.history = [];
  return out;
}

function remember(state) {
  state.history.push(checkpoint(state));
  if (state.history.length > 24) state.history.shift();
}

function applyEffects(state, effects) {
  if (!effects || !effects.length) return;
  for (let i = 0; i < effects.length; i++) {
    const ef = effects[i];
    if (!Array.isArray(ef) || ef.length < 3) continue;
    const key = ef[0];
    const op = ef[1];
    const val = ef[2];
    if (PERSISTENT_KEYS[key]) {
      if (state.progression === 'chapter') continue;
      if (op === '=') state.progress[key] = val;
      else if (op === '+') state.progress[key] = (state.progress[key] || 0) + val;
    } else {
      if (op === '=') state.flag[key] = val;
      else if (op === '+') state.flag[key] = (state.flag[key] || 0) + val;
    }
  }
}

function flags(state) {
  const out = Object.assign({}, state.flag);
  out.loop1 = state.progress && state.progress.loop1 ? 1 : 0;
  return out;
}

function matches(when, state) {
  if (!when) return true;
  if (when[0] === 'all') {
    for (let i = 1; i < when.length; i++) {
      if (!matches(when[i], state)) return false;
    }
    return true;
  }
  const f = flags(state);
  const key = when[0];
  const op = when[1];
  const target = when[2];
  const cur = Number(f[key] || 0);
  if (op === '==') return cur === target;
  if (op === '!=') return cur !== target;
  if (op === '<') return cur < target;
  if (op === '<=') return cur <= target;
  if (op === '>') return cur > target;
  if (op === '>=') return cur >= target;
  throw Error('未知分支条件: ' + op);
}

function visibleChoices(items, state) {
  const filtered = [];
  for (let i = 0; i < items.length; i++) {
    if (matches(items[i].when, state)) filtered.push(items[i]);
  }
  return filtered.length ? filtered : items;
}

function locate(graph, state) {
  for (let steps = 0; steps < 500; steps++) {
    if (state.node === '@end') return { type: 'end' };
    const n = graph.nodes[state.node];
    if (!n) throw Error('剧情连接缺失: ' + state.node);
    if (state.index < n.count) {
      if (n.ops && n.ops.indexOf(state.index) >= 0) return { type: 'op' };
      let offset = state.index;
      const chunks = n.chunks || [];
      for (let i = 0; i < chunks.length; i++) {
        const c = chunks[i];
        if (offset < c.count) {
          return { type: 'text', file: c.file, index: offset, title: n.title, chapter: n.chapter };
        }
        offset -= c.count;
      }
      throw Error('剧情块下标错误');
    }
    if (n.effects && n.effects.length) {
      applyEffects(state, n.effects);
    }
    if (state.progression !== 'chapter' && n.complete && n.complete.length) {
      for (let i = 0; i < n.complete.length; i++) {
        const endId = n.complete[i];
        state.progress[endId] = true;
        if (endId === 'loop1') state.progress.loop1 = true;
        if (endId === 'true') state.progress.clear_true = 1;
      }
    }
    if (n.choices && n.choices.length) return { type: 'choice', items: visibleChoices(n.choices, state) };
    const next = (n.nexts || []).find((x) => matches(x.when, state));
    if (!next) throw Error('剧情意外中断: ' + state.node);
    state.node = next.to;
    state.index = 0;
  }
  throw Error('剧情连接超出范围');
}

function advance(graph, state) {
  const p = locate(graph, state);
  if (p.type !== 'text' && p.type !== 'op') return p;
  remember(state);
  state.index++;
  return locate(graph, state);
}

function choose(graph, state, index) {
  const p = locate(graph, state);
  if (p.type !== 'choice') throw Error('当前位置没有选项');
  const o = p.items[index];
  if (!o) throw Error('选项不存在');
  remember(state);
  applyEffects(state, o.effects);
  state.node = o.to;
  state.index = 0;
  return locate(graph, state);
}

function skipChapter(graph, state) {
  const initial = locate(graph, state);
  if (initial.type !== 'text') return initial;
  remember(state);
  for (let steps = 0; steps < 500; steps++) {
    const n = graph.nodes[state.node];
    const stop = (n.ops || []).find((x) => x > state.index);
    state.index = stop === undefined ? n.count : stop;
    const p = locate(graph, state);
    if (p.type !== 'text' || p.chapter !== initial.chapter) return p;
  }
  throw Error('章节跳转超出范围');
}

function previous(graph, state) {
  if (!state.history.length) return locate(graph, state);
  const h = state.history;
  const s = h.pop();
  Object.assign(state, s, { history: h });
  return locate(graph, state);
}

export { create, checkpoint, restore, locate, advance, choose, skipChapter, previous, flags, matches };
'''

def patch_path_root(src_text: str, new_root: Path) -> str:
    return src_text.replace(r'Path(r"E:\Antigravity\nine-kokoiro-rw5")', f'Path(r"{new_root}")')

def main():
    ep1_ux = (EP1_ROOT / "src/pages/index/index.ux").read_text("utf-8")
    ep1_tjs_data = (EP1_ROOT / "tools/tjs_data.py").read_text("utf-8")
    ep1_plan = (EP1_ROOT / "tools/plan-portraits.py").read_text("utf-8")
    ep1_pack_exp = (EP1_ROOT / "tools/pack-expressions.py").read_text("utf-8")
    ep1_pack_story = (EP1_ROOT / "tools/pack-story.py").read_text("utf-8")
    ep1_prep_audio = (EP1_ROOT / "tools/prepare-audio.py").read_text("utf-8")
    ep1_prep_op = (EP1_ROOT / "tools/prepare-opening.py").read_text("utf-8")
    ep1_build_font = (EP1_ROOT / "tools/build-font.py").read_text("utf-8")
    ep1_calc = (EP1_ROOT / "tools/calc_budget.py").read_text("utf-8")
    ep1_audit = (EP1_ROOT / "tools/audit_package.py").read_text("utf-8")
    ep1_build_js = (EP1_ROOT / "tools/build.cjs").read_text("utf-8")
    ep1_repack = (EP1_ROOT / "tools/repack-rpk.cjs").read_text("utf-8")
    ep1_sig = (EP1_ROOT / "tools/rpk_signature.py").read_text("utf-8")
    ep1_emu_srv = (EP1_ROOT / "tools/emulator-server.cjs").read_text("utf-8")
    ep1_emu_aud = (EP1_ROOT / "tools/emulator-audio.cjs").read_text("utf-8")
    ep1_emu_cli = (EP1_ROOT / "tools/emulator-audio-client.js").read_text("utf-8")
    ep1_emu_html = (EP1_ROOT / "tools/emulator-view.html").read_text("utf-8")
    ep1_qa = (EP1_ROOT / "tools/qa_walkthrough.mjs").read_text("utf-8")
    ep1_handoff = (EP1_ROOT / "tools/package_handoff.py").read_text("utf-8")

    for cfg in EPISODES:
        root = Path(r"E:\Antigravity") / cfg["slug"]
        for d in ("src/common", "src/pages/index", "tools", "tests", "converted", "reports/stop1", "reports/stop2", "reports/stop3"):
            (root / d).mkdir(parents=True, exist_ok=True)
        (root / "episode.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), "utf-8")

        # Manifest, package.json, quickapp.config, app.ux
        (root / "src/manifest.json").write_text(json.dumps({
            "package": cfg["pkg"],
            "name": cfg["name"],
            "versionName": "0.1.1",
            "versionCode": 2,
            "minPlatformVersion": 1000,
            "minAPILevel": 1,
            "icon": "/common/logo.png",
            "deviceTypeList": ["watch"],
            "features": [{"name": "system.storage"}, {"name": "system.file"}, {"name": "system.prompt"}, {"name": "system.audio"}],
            "config": {"designWidth": 432, "logLevel": "log"},
            "router": {"entry": "pages/index", "pages": {"pages/index": {"component": "index"}}},
        }, ensure_ascii=False, indent=2), "utf-8")
        (root / "package.json").write_text(json.dumps({
            "name": cfg["slug"], "version": "0.1.1", "private": True, "license": "MIT",
            "scripts": {"build": "node tools/build.cjs", "test": "node --test tests/*.test.cjs"},
        }, ensure_ascii=False, indent=2), "utf-8")
        shutil.copy2(EP1_ROOT / "quickapp.config.js", root / "quickapp.config.js")
        shutil.copy2(EP1_ROOT / "src/config-watch.json", root / "src/config-watch.json")
        (root / "src/app.ux").write_text(
            f"<script>\nexport default {{\n  onCreate() {{ console.log('{cfg['logTag']} app created'); }},\n  onDestroy() {{ console.log('{cfg['logTag']} app destroyed'); }},\n}};\n</script>\n",
            "utf-8",
        )

        # Common JS modules
        for js_name in ("auto-reader.js", "chunk-codec.js"):
            shutil.copy2(EP1_ROOT / "src/common" / js_name, root / "src/common" / js_name)
        tm = (EP1_ROOT / "src/common/title-music.js").read_text("utf-8").replace("NINE_KOKOIRO_RW5", cfg["logTag"])
        (root / "src/common/title-music.js").write_text(tm, "utf-8")
        (root / "src/common/engine.js").write_text(ENGINE_JS, "utf-8")
        shutil.copy2(EP1_ROOT / "src/common/opening.js", root / "src/common/opening.js")

        # Adapt index.ux (dynamic chapter/gallery counts, prefix, logTag, loop/true labels)
        ux = ep1_ux
        ux = ux.replace("nine_kokoiro_rw5_", cfg["prefix"]).replace("NINE_KOKOIRO_RW5", cfg["logTag"])
        ux = ux.replace("const loopCleared = !!(p.loop1 || p.loop_my);", f"const loopCleared = !!(p.loop1 || p.{cfg['loopVar']});")
        ux = ux.replace("const trueCleared = !!(p.true || p.clear_true);", f"const trueCleared = !!(p.true || p.{cfg['cfVar']} || p.clear_true);")
        ux = ux.replace("通关一周目后解锁主视觉 2", f"完成{cfg['heroine']}分支节点后解锁主视觉 2")
        ux = ux.replace("CG 鉴赏 (22 组)", "{{galleryBtnLabel}}")
        ux = ux.replace("章节目录 (17 章)", "{{directoryBtnLabel}}")
        ux = ux.replace("主视觉 3',\n    endingDetail:", "主视觉 3',")
        ux = ux.replace("九條都 · 真结局达成", f"{cfg['heroine']} · 真结局达成")
        ux = ux.replace("一周目 · 轮回终点", cfg["loopEndName"])
        ux = ux.replace("已解锁全部标题主视觉与章节内容", cfg["trueEndDetail"])
        ux = ux.replace("已解锁二周目关键选项与标题主视觉 2", cfg["loopEndDetail"])
        ux = ux.replace("autoSpeed: 1,\n    speedLabel:", "autoSpeed: 1,\n    galleryBtnLabel: 'CG 鉴赏',\n    directoryBtnLabel: '章节目录',\n    speedLabel:")
        ux = ux.replace("this.soundLabel = '背景音乐：'", "this.galleryBtnLabel = 'CG 鉴赏 (' + (GRAPH.galleryGroups || 0) + ' 组)';\n    this.directoryBtnLabel = '章节目录 (' + ((GRAPH.chapters || []).length) + ' 章)';\n    this.soundLabel = '背景音乐：'")
        ux = ux.replace("  width: 93px;\n  height: 230px;", f"  width: {88 if cfg['key']=='ep2' else 81 if cfg['key']=='ep3' else 92}px;\n  height: 230px;")
        # Populate _galleryCount dynamically during openExtra / onInit from gallery.txt if needed, or load in onInit
        (root / "src/pages/index/index.ux").write_text(ux, "utf-8")

        # Tools
        (root / "tools/story_text.py").write_text(STORY_TEXT_PY, "utf-8")
        (root / "tools/prepare-story.py").write_text(PREPARE_STORY_PY, "utf-8")
        (root / "tools/prepare-ui.py").write_text(PREPARE_UI_PY, "utf-8")
        (root / "tools/prepare-images.py").write_text(PREPARE_IMAGES_PY, "utf-8")
        (root / "tools/tjs_data.py").write_text(ep1_tjs_data, "utf-8")
        ep3_fixed_plan = patch_path_root(ep1_plan, root).replace(
            '        if lpath in lt["by_path"]:\n            face_layers.append(lt["by_path"][lpath])',
            '        rk = lpath if lpath in lt["by_path"] else next((k for k in lt["by_path"] if k.endswith("/" + lpath)), None)\n        if rk:\n            face_layers.append(lt["by_path"][rk])',
        )
        (root / "tools/plan-portraits.py").write_text(ep3_fixed_plan, "utf-8")
        (root / "tools/pack-expressions.py").write_text(patch_path_root(ep1_pack_exp, root), "utf-8")
        ps_code = patch_path_root(ep1_pack_story, root).replace(
            "graph = json.loads((ROOT / \"converted\" / \"graph.json\").read_text(\"utf-8\"))",
            "graph = json.loads((ROOT / \"converted\" / \"graph.json\").read_text(\"utf-8\"))\ngal_p = ROOT / \"src\" / \"common\" / \"gallery.txt\"\nif gal_p.exists():\n    graph[\"galleryGroups\"] = len(json.loads(gal_p.read_text(\"utf-8\")))",
        )
        (root / "tools/pack-story.py").write_text(ps_code, "utf-8")
        (root / "tools/calc_budget.py").write_text(patch_path_root(ep1_calc, root), "utf-8")
        (root / "tools/repack-rpk.cjs").write_text(ep1_repack, "utf-8")
        (root / "tools/rpk_signature.py").write_text(ep1_sig, "utf-8")

        aud = patch_path_root(ep1_prep_audio, root).replace(r'Path(r"G:\SteamLibrary\steamapps\common\nine_kokoiro")', f'Path(r"{cfg["gameRoot"]}")')
        (root / "tools/prepare-audio.py").write_text(aud, "utf-8")

        # prepare-opening.py + auto-updates opening.js duration/frameCount/fps!
        op_py = patch_path_root(ep1_prep_op, root) + f'''
# Auto-sync src/common/opening.js timing constants to exact video duration & FPS
op_js = (
    f"// 9-nine- OP movie timeline ({{WIDTH}}x{{HEIGHT}} JPEG q{{JPEG_QUALITY}} @ {{FPS}}fps, {{len(timeline_frames)}} frames).\\n"
    f"export const OPENING_DURATION = {{duration_ms}};\\n"
    f"export const OPENING_FRAMES = {{len(timeline_frames)}};\\n"
    f"export const OPENING_FPS = {{FPS}};\\n"
    + (ROOT / "src" / "common" / "opening.js").read_text("utf-8").split("export const OPENING_FPS", 1)[1].split("\\n", 1)[1]
)
(ROOT / "src" / "common" / "opening.js").write_text(op_js, "utf-8")
'''
        (root / "tools/prepare-opening.py").write_text(op_py, "utf-8")

        bf = patch_path_root(ep1_build_font, root).replace("NineKokoiroWatchText", f"Nine{cfg['key'].title()}WatchText")
        bf = bf.replace("九次九日九重色九次九日九重色九條都", cfg["name"] + cfg["heroine"])
        (root / "tools/build-font.py").write_text(bf, "utf-8")

        bjs = ep1_build_js.replace("com.antigravity.nine_kokoiro.rw5", cfg["pkg"]).replace("nine-kokoiro-rw5-v", f"{cfg['slug']}-v")
        (root / "tools/build.cjs").write_text(bjs, "utf-8")

        aud_pkg = ep1_audit.replace("com.antigravity.nine_kokoiro.rw5", cfg["pkg"]).replace("9-nine- 九次九日九重色", cfg["name"])
        (root / "tools/audit_package.py").write_text(aud_pkg, "utf-8")

        esrv = (
            ep1_emu_srv.replace("NineKokoiroRW5", cfg["vvdName"])
            .replace("com.antigravity.nine_kokoiro.rw5", cfg["pkg"])
            .replace("nine_kokoiro_rw5", cfg["pkg"].split(".")[2])
            .replace("NINE_KOKOIRO_RW5", cfg["logTag"])
            .replace("5580", str(cfg["serialPort"]))
            .replace("8580", str(cfg["grpcPort"]))
            .replace("10080", str(cfg["debugPort"]))
            .replace("43200", str(cfg["controlPort"]))
        )
        (root / "tools/emulator-server.cjs").write_text(esrv, "utf-8")
        (root / "tools/emulator-audio.cjs").write_text(ep1_emu_aud.replace("NINE_KOKOIRO_RW5", cfg["logTag"]), "utf-8")
        (root / "tools/emulator-audio-client.js").write_text(ep1_emu_cli, "utf-8")

        ehtml = (
            ep1_emu_html.replace("9-nine- 九次九日九重色", cfg["name"])
            .replace("NineKokoiroRW5", cfg["vvdName"])
            .replace("com.antigravity.nine_kokoiro.rw5", cfg["pkg"])
            .replace("17 章目录", f"{len(cfg['chapters'])} 章目录")
        )
        (root / "tools/emulator-view.html").write_text(ehtml, "utf-8")

        eqa = (
            ep1_qa.replace("nine-kokoiro-rw5-v", f"{cfg['slug']}-v")
            .replace("43200", str(cfg["controlPort"]))
            .replace("NINE_KOKOIRO_RW5", cfg["logTag"])
            .replace("com.antigravity.nine_kokoiro.rw5", cfg["pkg"])
        )
        (root / "tools/qa_walkthrough.mjs").write_text(eqa, "utf-8")

        hoff = patch_path_root(ep1_handoff, root).replace("nine-kokoiro-rw5-v", f"{cfg['slug']}-v").replace("com.antigravity.nine_kokoiro.rw5", cfg["pkg"])
        (root / "tools/package_handoff.py").write_text(hoff, "utf-8")

        print(f"Scaffolded {cfg['slug']} cleanly.")

if __name__ == "__main__":
    main()
