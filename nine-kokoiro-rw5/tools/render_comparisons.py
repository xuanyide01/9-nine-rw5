"""Render 3 side-by-side (Original 9-nine- PC vs REDMI Watch 5 432x514 UI) comparison images for Stop 2."""
import json
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"E:\Antigravity\nine-kokoiro-rw5")
EXT = ROOT / "probe" / "extracted"
UIPSD = ROOT / "probe" / "uipsd_decoded"
UI_DIR = ROOT / "src" / "common" / "ui"
OUT_DIR = ROOT / "reports" / "stop2"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NINE_FONT = ROOT / "src" / "common" / "nine-text.otf"
SYS_FONT = pathlib.Path(r"C:\Windows\Fonts\msyh.ttc")


def get_font(size: int, use_nine: bool = True) -> ImageFont.FreeTypeFont:
    p = NINE_FONT if use_nine else (SYS_FONT if SYS_FONT.exists() else NINE_FONT)
    return ImageFont.truetype(str(p), size)


def alpha_paste_clipped(dst: Image.Image, src: Image.Image, x: int, y: int) -> None:
    """Alpha-composite src onto dst even when x or y is negative or extends past edges."""
    sw, sh = src.size
    dw, dh = dst.size
    sx0 = max(0, -x)
    sy0 = max(0, -y)
    dx0 = max(0, x)
    dy0 = max(0, y)
    cw = min(sw - sx0, dw - dx0)
    ch = min(sh - sy0, dh - dy0)
    if cw <= 0 or ch <= 0:
        return
    crop = src.crop((sx0, sy0, sx0 + cw, sy0 + ch))
    dst.alpha_composite(crop, (dx0, dy0))


def make_sheet(title_text: str, orig_im: Image.Image, watch_im: Image.Image, out_name: str) -> pathlib.Path:
    pad = 28
    header_h = 56
    orig_w = 560
    orig_h = round(orig_im.height * orig_w / orig_im.width)
    orig_scaled = orig_im.convert("RGBA").resize((orig_w, orig_h), Image.Resampling.LANCZOS)

    total_w = pad + orig_w + pad + 432 + pad
    total_h = header_h + max(orig_h, 514) + pad + 34
    sheet = Image.new("RGBA", (total_w, total_h), (10, 26, 44, 255))
    draw = ImageDraw.Draw(sheet)
    hfont = get_font(20, use_nine=False)
    sfont = get_font(16, use_nine=False)
    draw.text((pad, 16), title_text, font=hfont, fill=(234, 247, 253, 255))

    # Left: PC Original
    oy = header_h + (max(orig_h, 514) - orig_h) // 2
    sheet.alpha_composite(orig_scaled, (pad, oy))
    draw.rectangle((pad - 1, oy - 1, pad + orig_w, oy + orig_h), outline=(85, 190, 234, 200), width=1)
    draw.text((pad, oy + orig_h + 10), f"PC 原作画面 ({orig_im.width}×{orig_im.height})", font=sfont, fill=(167, 238, 248, 255))

    # Right: Watch 5 432x514 1:1
    wx = pad + orig_w + pad
    wy = header_h
    sheet.alpha_composite(watch_im.convert("RGBA"), (wx, wy))
    draw.rounded_rectangle((wx - 2, wy - 2, wx + 433, wy + 515), radius=34, outline=(139, 224, 254, 255), width=2)
    draw.text((wx, wy + 522), "REDMI Watch 5 (432×514 · 1:1 实寸渲染)", font=sfont, fill=(139, 224, 254, 255))

    out_p = OUT_DIR / out_name
    sheet.convert("RGB").save(out_p, format="PNG", optimize=True)
    return out_p


# ==============================================================================
# Comparison 1: Title Screen (3-CG switcher + vertical logo + skewed buttons)
# ==============================================================================
orig_title = Image.open(EXT / "data" / "image" / "title_bg.png").convert("RGBA")
for lid, lx, ly in [
    ("567", -2, 6),       # @logo/lay
    ("2214", 1079, 9),    # bgselect_flame
    ("2227", 1105, 15),   # bgselect_1_on
    ("2218", 1151, 15),   # bgselect_2_off
    ("2220", 1198, 15),   # bgselect_3_off
    ("2197", 1026, 141),  # New Game
    ("2198", 1034, 199),  # Load Game
    ("2199", 1043, 258),  # Config
    ("2200", 1051, 317),  # Gallery
    ("2201", 1059, 375),  # Home Page
    ("2202", 1067, 434),  # End Game
]:
    layer = Image.open(UIPSD / "title" / f"{lid}.png").convert("RGBA")
    alpha_paste_clipped(orig_title, layer, lx, ly)

w_title = Image.open(UI_DIR / "title-bg1.jpg").convert("RGBA")
w_logo = Image.open(UI_DIR / "title-logo.png").convert("RGBA")
w_title.alpha_composite(w_logo, (16, 18))

d1 = ImageDraw.Draw(w_title)
# Top-right 1 | 2 | 3 BG Switcher bar
bar_x, bar_y, bar_w, bar_h = 432 - 18 - 134, 18, 134, 42
d1.rounded_rectangle((bar_x, bar_y, bar_x + bar_w, bar_y + bar_h), radius=18, fill=(7, 50, 86, 217), outline=(139, 224, 254, 255), width=2)
for idx, lbl in enumerate(("1", "2", "3")):
    bx = bar_x + 9 + idx * 40
    by = bar_y + 6
    active = idx == 0
    fill = (139, 224, 254, 255) if active else (7, 50, 86, 255)
    tcol = (7, 50, 86, 255) if active else (176, 236, 255, 255)
    d1.rounded_rectangle((bx, by, bx + 34, by + 30), radius=14, fill=fill)
    d1.text((bx + 17, by + 15), lbl, font=get_font(18), fill=tcol, anchor="mm")

# Lower-right 5 pure original 9-nine- buttons matching index.ux
menu_items = [
    ("img", "btn-new.png"),
    ("img", "btn-load.png"),
    ("img", "btn-config.png"),
    ("img", "btn-gallery.png"),
    ("img", "btn-end.png"),
]
base_y = 514 - 24 - len(menu_items) * 40 + 4
btn_x = 432 - 18 - 188
for idx, (kind, val) in enumerate(menu_items):
    by = base_y + idx * 40
    if kind == "img":
        bim = Image.open(UI_DIR / val).convert("RGBA").resize((188, 36), Image.Resampling.LANCZOS)
        w_title.alpha_composite(bim, (btn_x, by))
        d1.rectangle((btn_x, by, btn_x + 188, by + 36), outline=(85, 190, 234, 255), width=1)
    else:
        d1.rectangle((btn_x, by, btn_x + 188, by + 36), fill=(7, 50, 86, 255), outline=(85, 190, 234, 255), width=1)
        d1.text((btn_x + 22, by + 18), val, font=get_font(20), fill=(234, 247, 253, 255), anchor="lm")

p1 = make_sheet("对照图 1：标题界面（原作 9-nine- 竖排Logo/1-2-3背景切换/斜切按钮 -> Watch 5）", orig_title, w_title, "comparison_1_title.png")


# ==============================================================================
# Comparison 2: Dialogue + Multi-Portrait / Expression Atlas
# ==============================================================================
def decode_chunk(raw):
    out = []
    cur_bg = ""
    cur_sp = []
    for f in raw:
        if isinstance(f, dict) and f.get("kind") == "op":
            out.append(f)
            continue
        if "b" in f:
            cur_bg = f["b"]
        if "p" in f:
            cur_sp = []
            for s in f["p"]:
                height = s[13] if len(s) > 13 and s[13] else 243
                top = 4 if height >= 200 else 243 - height
                sp = {
                    "src": s[0],
                    "width": s[1],
                    "height": height,
                    "left": s[2],
                    "top": top,
                    "opacity": 1.0 if len(s) < 4 or s[3] is None else s[3],
                }
                if len(s) >= 13 and s[4]:
                    sp.update(
                        patch=s[4],
                        patchWidth=s[5],
                        patchHeight=s[6],
                        patchLeft=s[7],
                        patchTop=s[8],
                        patchAtlasWidth=s[9],
                        patchAtlasHeight=s[10],
                        patchImageLeft=s[11],
                        patchImageTop=s[12],
                    )
                cur_sp.append(sp)
        out.append({"speaker": f.get("s", ""), "text": f.get("t", ""), "art": {"background": cur_bg, "sprites": cur_sp}})
    return out


graph_txt = (ROOT / "src" / "common" / "graph.js").read_text("utf-8")
graph = json.loads(graph_txt.split("export const GRAPH = ", 1)[1].rstrip(";\r\n "))

sample_frame = None
sample_node = None
for nid, n in graph["nodes"].items():
    for ch in n.get("chunks", []):
        arr = decode_chunk(json.loads((ROOT / "src" / "common" / "story" / ch["file"]).read_text("utf-8")))
        for fr in arr:
            sp_list = fr.get("art", {}).get("sprites", [])
            if fr.get("speaker") in ("都", "九条", "九條都") and len(sp_list) >= 1 and 18 <= len(fr.get("text", "")) <= 48:
                if any(s.get("patch") for s in sp_list) and fr["art"]["background"].startswith("/common/images/"):
                    sample_frame = fr
                    sample_node = n
                    break
        if sample_frame:
            break
    if sample_frame:
        break

assert sample_frame is not None, "Could not find Miyako dialogue sample frame"

# Render Watch 5 432x514 play screen
w_play = Image.new("RGBA", (432, 514), (6, 31, 56, 255))
bg_im = Image.open(ROOT / "src" / sample_frame["art"]["background"].lstrip("/")).convert("RGBA")
w_play.alpha_composite(bg_im.resize((432, 243), Image.Resampling.LANCZOS), (0, 0))

for sp in sample_frame["art"]["sprites"]:
    body_im = Image.open(ROOT / "src" / sp["src"].lstrip("/")).convert("RGBA").resize((sp["width"], sp["height"]), Image.Resampling.LANCZOS)
    alpha_paste_clipped(w_play, body_im, sp["left"], sp["top"])
    if sp.get("patch"):
        atlas_im = Image.open(ROOT / "src" / sp["patch"].lstrip("/")).convert("RGBA").resize(
            (sp["patchAtlasWidth"], sp["patchAtlasHeight"]), Image.Resampling.LANCZOS
        )
        sx = -sp["patchImageLeft"]
        sy = -sp["patchImageTop"]
        face_crop = atlas_im.crop((sx, sy, sx + sp["patchWidth"], sy + sp["patchHeight"]))
        alpha_paste_clipped(w_play, face_crop, sp["patchLeft"], sp["patchTop"])

d2 = ImageDraw.Draw(w_play)
# Dialogue Panel (y=243..514)
d2.rectangle((0, 243, 432, 514), fill=(8, 41, 74, 255))
d2.rectangle((0, 243, 432, 245), fill=(85, 190, 234, 255))
# Speaker row (y=245..281)
d2.rectangle((0, 245, 432, 281), fill=(13, 64, 111, 255))
np_im = Image.open(UI_DIR / "nameplate.png").convert("RGBA").resize((148, 28), Image.Resampling.LANCZOS)
w_play.alpha_composite(np_im, (12, 249))
d2.text((12 + 74, 249 + 14), sample_frame["speaker"], font=get_font(19), fill=(7, 50, 86, 255), anchor="mm")
d2.text((432 - 16, 245 + 18), sample_node["chapter"], font=get_font(18), fill=(167, 238, 248, 255), anchor="rm")

# Dialogue text (24px, #f4fcfe, Kinsoku punctuation rules matching index.ux)
NO_START = set("，。、！？：；」』】）〉》…—·～.,!?:;)]}")
NO_END = set("「『【（〈《([")
txt = sample_frame["text"]
lines = []
cur = ""
cur_w = 0.0
max_w = 16.0
for c in txt:
    if c == "\n":
        lines.append(cur)
        cur = ""
        cur_w = 0.0
        continue
    cw = 0.55 if ord(c) < 0x80 else 1.0
    if cur_w + cw > max_w + 0.01 and cur:
        if c in NO_START and cur_w + cw <= max_w + 1.05:
            cur += c
            lines.append(cur)
            cur = ""
            cur_w = 0.0
            continue
        if len(cur) > 1 and cur[-1] in NO_END:
            pull = cur[-1]
            lines.append(cur[:-1])
            cur = pull + c
            cur_w = (0.55 if ord(pull) < 0x80 else 1.0) + cw
            continue
        lines.append(cur)
        cur = c
        cur_w = cw
        continue
    cur += c
    cur_w += cw
if cur:
    lines.append(cur)
for idx, ln in enumerate(lines[:4]):
    d2.text((24, 291 + idx * 34), ln, font=get_font(24), fill=(244, 252, 254, 255))

# Click glyph
cg_im = Image.open(UI_DIR / "clickglyph.png").convert("RGBA").resize((20, 20), Image.Resampling.LANCZOS)
w_play.alpha_composite(cg_im, (432 - 18 - 20, 514 - 58 - 20))

# Toolbar (y=460..514, bezel-safe insets)
d2.rectangle((0, 460, 432, 514), fill=(6, 33, 61, 255))
d2.line((0, 460, 432, 460), fill=(29, 100, 150, 255), width=1)
tool_defs = [
    (34, "上一句", (13, 64, 111, 255), (234, 247, 253, 255)),
    (160, "菜单", (13, 64, 111, 255), (234, 247, 253, 255)),
    (286, "下一句 ›", (0, 119, 190, 255), (255, 255, 255, 255)),
]
for tx, tlbl, tbg, tfg in tool_defs:
    d2.rounded_rectangle((tx, 467, tx + 112, 501), radius=10, fill=tbg, outline=(85, 190, 234, 255), width=1)
    d2.text((tx + 56, 484), tlbl, font=get_font(19), fill=tfg, anchor="mm")

# Left: PC Original 1280x720 dialogue composition using message_cn.pimg layers
ref2 = w_play.crop((0, 0, 432, 243)).resize((1280, 720), Image.Resampling.LANCZOS)
f1_lay = Image.open(UIPSD / "message_cn" / "2519.png").convert("RGBA")
f1_name = Image.open(UIPSD / "message_cn" / "2557.png").convert("RGBA")
sysbtns = Image.open(UIPSD / "message_cn" / "5389.png").convert("RGBA")
alpha_paste_clipped(ref2, f1_lay, 0, 533)
alpha_paste_clipped(ref2, f1_name, 233, 491)
alpha_paste_clipped(ref2, sysbtns, 580, 689)
dr2 = ImageDraw.Draw(ref2)
dr2.text((284 + 94, 506 + 14), sample_frame["speaker"], font=get_font(26), fill=(7, 50, 86, 255), anchor="mm")
for idx, ln in enumerate(lines[:3]):
    dr2.text((250, 564 + idx * 38), ln, font=get_font(28), fill=(244, 252, 254, 255))

p2 = make_sheet("对照图 2：立绘+表情图集与钴蓝青框对话界面（原作 message_cn.pimg -> Watch 5）", ref2, w_play, "comparison_2_dialogue_portrait.png")


# ==============================================================================
# Comparison 3: Choices Screen (Original hexagonal select_normal.png bars)
# ==============================================================================
choice_node = graph["nodes"]["n21"]  # 第04章: 迅速趴下。 / 挺身保护九条。
orig_sel_norm = Image.open(EXT / "data" / "main" / "select_normal.png").convert("RGBA")
orig_sel_over = Image.open(EXT / "data" / "main" / "select_over.png").convert("RGBA")

ref3 = bg_im.resize((1280, 720), Image.Resampling.LANCZOS)
dim = Image.new("RGBA", (1280, 720), (6, 31, 56, 130))
ref3.alpha_composite(dim, (0, 0))
dr3 = ImageDraw.Draw(ref3)
for idx, opt in enumerate(choice_node["choices"]):
    bar = orig_sel_over if idx == 0 else orig_sel_norm
    bx = (1280 - bar.width) // 2
    by = 230 + idx * 145
    alpha_paste_clipped(ref3, bar, bx, by)
    dr3.text((640, by + bar.height // 2), opt["text"], font=get_font(32), fill=(244, 252, 254, 255), anchor="mm")

w_choice = Image.new("RGBA", (432, 514), (6, 31, 56, 255))
d3 = ImageDraw.Draw(w_choice)
d3.text((216, 46), "选择下一步", font=get_font(24), fill=(139, 224, 254, 255), anchor="mm")
w_bar = Image.open(UI_DIR / "select-normal.png").convert("RGBA").resize((392, 50), Image.Resampling.LANCZOS)
for idx, opt in enumerate(choice_node["choices"]):
    by = 104 + idx * 70
    w_choice.alpha_composite(w_bar, (20, by))
    d3.text((216, by + 25), opt["text"], font=get_font(21), fill=(244, 252, 254, 255), anchor="mm")

d3.rounded_rectangle((126, 446, 306, 490), radius=12, fill=(13, 64, 111, 255), outline=(85, 190, 234, 255), width=1)
d3.text((216, 468), "打开菜单", font=get_font(20), fill=(234, 247, 253, 255), anchor="mm")

p3 = make_sheet("对照图 3：分支选项界面（原作 select_normal.png 六角青框选项条 -> Watch 5）", ref3, w_choice, "comparison_3_choices.png")

print(json.dumps({"screenshots": [str(p1), str(p2), str(p3)], "sampleSpeaker": sample_frame["speaker"], "sampleText": sample_frame["text"]}, ensure_ascii=False, indent=2))
