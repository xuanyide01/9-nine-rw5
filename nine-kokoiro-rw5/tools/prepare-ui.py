"""Build authentic 9-nine- watch UI assets & 192x192 circular icon from original data.xp3 & evimage.xp3 assets."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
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
        "id": aid,
        "source": src_desc,
        "path": "/" + out_p.relative_to(ROOT / "src").as_posix(),
        "width": im.width,
        "height": im.height,
        "mode": im.mode,
        "bytes": out_p.stat().st_size,
        "note": note,
    })


# 1. Three Title Backgrounds (432x514 JPEG q=78, centered on heroine Miyako)
for idx, fname in enumerate(["title_bg.png", "title_bg2.png", "title_bg3.png"], start=1):
    src_p = EXT / "data" / "image" / fname
    im = Image.open(src_p).convert("RGB")
    # Crop 605x720 center region (ratio 432/514 = 0.8405) shifted slightly right to keep Miyako centered
    crop_w = round(720 * 432 / 514)  # 605
    x0 = (1280 - crop_w) // 2 + 40
    x0 = max(0, min(1280 - crop_w, x0))
    cropped = im.crop((x0, 0, x0 + crop_w, 720)).resize((432, 514), Image.Resampling.LANCZOS)
    out_p = UI_DEST / f"title-bg{idx}.jpg"
    cropped.save(out_p, format="JPEG", optimize=True, quality=78, subsampling=2)
    record(f"title-bg{idx}", f"data.xp3:image/{fname}", out_p, "9-nine- 标题主视觉 (HD)")

# 2. Original 9-nine- Vertical Title Logo (uipsd/title.pimg layer 567 @logo/lay 215x532)
logo_src = UIPSD / "title" / "567.png"
logo_im = Image.open(logo_src).convert("RGBA")
bbox = logo_im.getbbox()
if bbox:
    logo_im = logo_im.crop(bbox)
# Scale cleanly to height=230px for watch top-left placement
lw = max(1, round(logo_im.width * 230 / logo_im.height))
logo_watch = logo_im.resize((lw, 230), Image.Resampling.LANCZOS)
logo_out = UI_DEST / "title-logo.png"
logo_watch.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
    logo_out, format="PNG", optimize=True, compress_level=9
)
record("title-logo", "data.xp3:uipsd/title.pimg#567", logo_out, "原作 9-nine- 竖排标题 Logo")

# 3. Original 9-nine- Title Menu Buttons (from title.pimg layers 2197..2202)
BTN_LAYERS = [
    ("btn-new", "2197", "New Game"),
    ("btn-load", "2198", "Load Game"),
    ("btn-config", "2199", "Config"),
    ("btn-gallery", "2200", "Gallery"),
    ("btn-end", "2202", "End Game"),
]
for bid, lid, lbl in BTN_LAYERS:
    bim = Image.open(UIPSD / "title" / f"{lid}.png").convert("RGBA")
    bb = bim.getbbox()
    if bb:
        bim = bim.crop(bb)
    # Crop left 240px where the English label sits cleanly, scale to 188x36
    bim_crop = bim.crop((0, 0, min(240, bim.width), bim.height))
    bim_rs = bim_crop.resize((188, 36), Image.Resampling.LANCZOS)
    bout = UI_DEST / f"{bid}.png"
    bim_rs.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
        bout, format="PNG", optimize=True, compress_level=9
    )
    record(bid, f"data.xp3:uipsd/title.pimg#{lid} ({lbl})", bout, f"原作标题按钮 {lbl}")

# 4. Original 9-nine- Choice Bars (main/select_normal.png & select_over.png 830x108 -> 392x50)
for sname in ("select_normal", "select_over"):
    sim = Image.open(EXT / "data" / "main" / f"{sname}.png").convert("RGBA")
    bb = sim.getbbox()
    if bb:
        sim = sim.crop(bb)
    sim_rs = sim.resize((392, 50), Image.Resampling.LANCZOS)
    sout = UI_DEST / f"{sname.replace('_', '-')}.png"
    sim_rs.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
        sout, format="PNG", optimize=True, compress_level=9
    )
    record(sname.replace("_", "-"), f"data.xp3:main/{sname}.png", sout, "原作选项条底图")

# 5. Original 9-nine- Nameplate Slice (message_cn.pimg#2557 282x51 -> 148x28)
np_im = Image.open(UIPSD / "message_cn" / "2557.png").convert("RGBA")
np_bb = np_im.getbbox()
if np_bb:
    np_im = np_im.crop(np_bb)
np_rs = np_im.resize((148, 28), Image.Resampling.LANCZOS)
np_out = UI_DEST / "nameplate.png"
np_rs.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
    np_out, format="PNG", optimize=True, compress_level=9
)
record("nameplate", "data.xp3:uipsd/cn/message_cn.pimg#2557", np_out, "原作对话角色铭牌")

# 6. Original 9-nine- Click Glyph (main/clickglyph.png 41x451 sprite sheet -> first frame 41x41 -> 20x20)
cg_im = Image.open(EXT / "data" / "main" / "clickglyph.png").convert("RGBA")
cg_f0 = cg_im.crop((0, 0, cg_im.width, cg_im.width)).resize((20, 20), Image.Resampling.LANCZOS)
cg_out = UI_DEST / "clickglyph.png"
cg_f0.save(cg_out, format="PNG", optimize=True)
record("clickglyph", "data.xp3:main/clickglyph.png (frame 0)", cg_out, "原作翻页提示光标")

# 7. 192x192 RGBA Circular App Icon cropped cleanly from Miyako CG (ev102d.png / title_bg.png)
# Let's check ev102d.png vs title_bg.png: title_bg.png top-center/right has crisp Miyako close-up!
icon_src = Image.open(EXT / "evimage" / "ev102d.png").convert("RGBA")
# Crop Miyako face/bust area from ev102d.png (1280x720) — or use title_bg.png face region
tbg = Image.open(EXT / "data" / "image" / "title_bg.png").convert("RGBA")
# In title_bg.png (1280x720), Miyako's head is around x=480..880, y=20..420
crop_sz = 380
cx0 = 490
cy0 = 15
face_crop = tbg.crop((cx0, cy0, cx0 + crop_sz, cy0 + crop_sz)).resize((192, 192), Image.Resampling.LANCZOS)
mask = Image.new("L", (192, 192), 0)
draw = ImageDraw.Draw(mask)
draw.ellipse((4, 4, 188, 188), fill=255)
# Subtle 9-nine- cyan ring border
icon_rgba = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
icon_rgba.paste(face_crop, (0, 0), mask=mask)
ring = ImageDraw.Draw(icon_rgba)
ring.ellipse((4, 4, 188, 188), outline=(139, 224, 254, 240), width=4)
icon_out = ROOT / "src" / "common" / "logo.png"
icon_rgba.save(icon_out, format="PNG", optimize=True)
record("app-logo", "data.xp3:image/title_bg.png (Miyako bust circle)", icon_out, "192x192 RGBA 圆形应用图标")

# Palette metadata sampled directly from uipsd_decoded layers
palette = {
    "primaryNavy": "#073256",
    "deepBlue": "#024878",
    "azure": "#0077be",
    "cyanGlow": "#8be0fe",
    "cyanSoft": "#a7eef8",
    "icePanel": "#eaf7fd",
    "galleryPink": "#ff9fc2",
    "msgBg": "#08294a",
    "msgBar": "#0d406f",
    "nameplateCyan": "#b0ecff",
}

ui_meta = {
    "palette": palette,
    "assets": assets,
    "totalBytes": sum(a["bytes"] for a in assets),
}
(ROOT / "converted" / "ui-assets.json").write_text(json.dumps(ui_meta, ensure_ascii=False, indent=2), "utf-8")
(ROOT / "reports" / "stop1" / "ui.json").write_text(json.dumps(ui_meta, ensure_ascii=False, indent=2), "utf-8")
print(json.dumps({"assetCount": len(assets), "totalBytes": ui_meta["totalBytes"]}, indent=2))
