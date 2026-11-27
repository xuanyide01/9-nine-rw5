"""Build authentic 9-nine- watch UI assets & 192x192 circular icon from episode data.xp3 assets."""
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
title_files = CFG.get("titleBgFiles") or ["title_bg.png", "title_bg2.png", "title_bg3.png"]
for idx, fname in enumerate(title_files, start=1):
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
