"""Build authentic 9-nine- ARTEISIA watch UI assets & 192x192 circular icon from extracted data.xp3 assets."""
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "episode.json").read_text("utf-8"))
EXT = ROOT / "probe" / "extracted"
UIPSD = ROOT / "probe" / "uipsd_decoded"
UI_DEST = ROOT / "src" / "common" / "ui"
UI_DEST.mkdir(parents=True, exist_ok=True)
(ROOT / "converted").mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)
FFMPEG = Path(r"D:\codex\2026-09-06\g\work\libs\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")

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


# 1920x1080 Title CG -> 908x1080 -> 432x514
src_tbg = EXT / "data" / "image" / "title_bg.png"
im_tbg = Image.open(src_tbg).convert("RGB")
crop_w = round(im_tbg.height * 432 / 514)  # 908 for 1080p
x0 = max(0, min(im_tbg.width - crop_w, CFG["bgCropsX"][0]))
cropped = im_tbg.crop((x0, 0, x0 + crop_w, im_tbg.height)).resize((432, 514), Image.Resampling.LANCZOS)
out_tbg = UI_DEST / "title-bg1.jpg"
cropped.save(out_tbg, format="JPEG", optimize=True, quality=84, subsampling=0)
record("title-bg1", "data.xp3:image/title_bg.png", out_tbg, "as:9-nine- ARTEISIA 标题主视觉 (FHD)")


def extract_arteisia_logo() -> Image.Image:
    """Extract crisp as:9-nine- ARTEISIA logo from white-bg OP card at 96.5s and add subtle sky-legibility glow."""
    tmp = ROOT / "probe" / "logo_raw.png"
    subprocess.run(
        [str(FFMPEG), "-y", "-ss", "00:01:36.5", "-i", str(EXT / "data" / "video" / "op.wmv"), "-frames:v", "1", str(tmp)],
        check=True,
        capture_output=True,
    )
    raw = Image.open(tmp).convert("RGBA").crop((680, 190, 1260, 840))
    px = raw.load()
    w, h = raw.size
    # Corner color of white vignette card (~242) -> compute alpha from max distance to white vignette
    bg_r, bg_g, bg_b = 243, 243, 246
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            # Distance from pale background
            dr = max(0, bg_r - r)
            dg = max(0, bg_g - g)
            db = max(0, bg_b - b)
            diff = max(dr, dg, db)
            if diff <= 12:
                px[x, y] = (255, 255, 255, 0)
            else:
                a = min(255, int(diff * 2.15))
                # Un-premultiply slightly while keeping deep blues/purples rich
                af = max(0.25, a / 255.0)
                nr = max(0, min(255, int(bg_r - (bg_r - r) / af)))
                ng = max(0, min(255, int(bg_g - (bg_g - g) / af)))
                nb = max(0, min(255, int(bg_b - (bg_b - b) / af)))
                px[x, y] = (nr, ng, nb, a)
    bbox = raw.getbbox()
    if bbox:
        pad = 14
        raw = raw.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(w, bbox[2] + pad), min(h, bbox[3] + pad)))
    # Add soft white luminous backing halo so pastel gradient '9' pops cleanly over sky
    alpha = raw.getchannel("A")
    glow_mask = alpha.filter(ImageFilter.GaussianBlur(radius=6))
    glow = Image.new("RGBA", raw.size, (255, 255, 255, 0))
    glow.putalpha(glow_mask.point(lambda v: min(255, int(v * 0.9))))
    out = Image.alpha_composite(glow, raw)
    if out.getbbox():
        out = out.crop(out.getbbox())
    return out


logo_im = extract_arteisia_logo()
lh = 148
lw = max(1, round(logo_im.width * lh / logo_im.height))
logo_out = UI_DEST / "title-logo.png"
logo_im.resize((lw, lh), Image.Resampling.LANCZOS).quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
    logo_out, format="PNG", optimize=True, compress_level=9
)
record("title-logo", "data.xp3:video/op.wmv@96.5s", logo_out, "as:9-nine- ARTEISIA 标题 Logo")

tj = json.loads((UIPSD / "title.json").read_text("utf-8"))
layer_by_name = {lyr.get("name", ""): str(lyr.get("layer_id")) for lyr in tj.get("layers", [])}

for bid, lname, lbl in [
    ("btn-new", "@NEW:off", "New Game"),
    ("btn-load", "@LOAD:off", "Load Game"),
    ("btn-config", "@CONFIG:off", "Config"),
    ("btn-gallery", "@GALLERY:off", "Gallery"),
    ("btn-end", "@END:off", "End Game"),
]:
    lid = layer_by_name[lname]
    bim = Image.open(UIPSD / "title" / f"{lid}.png").convert("RGBA")
    if bim.getbbox():
        bim = bim.crop(bim.getbbox())
    bim = bim.resize((188, 36), Image.Resampling.LANCZOS)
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

mj = json.loads((UIPSD / "message.json").read_text("utf-8"))
np_lid = next(str(l["layer_id"]) for l in mj.get("layers", []) if l.get("name") == "@frame1_name_lay")
np_im = Image.open(UIPSD / "message" / f"{np_lid}.png").convert("RGBA")
if np_im.getbbox():
    np_im = np_im.crop(np_im.getbbox())
np_out = UI_DEST / "nameplate.png"
np_im.resize((148, 28), Image.Resampling.LANCZOS).quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
    np_out, format="PNG", optimize=True, compress_level=9
)
record("nameplate", f"data.xp3:uipsd/message.pimg#{np_lid}", np_out, "原作对话角色铭牌")

cg_im = Image.open(EXT / "data" / "main" / "clickglyph.png").convert("RGBA")
frame_sz = min(cg_im.width, cg_im.height)
cg_out = UI_DEST / "clickglyph.png"
cg_im.crop((0, 0, frame_sz, frame_sz)).resize((20, 20), Image.Resampling.LANCZOS).save(cg_out, format="PNG", optimize=True)
record("clickglyph", "data.xp3:main/clickglyph.png (frame 0)", cg_out, "原作翻页提示光标")

# 192x192 circular heroine icon
tbg_rgba = Image.open(src_tbg).convert("RGBA")
ix, iy, isz = CFG["iconCrop"]
face_crop = tbg_rgba.crop((ix, iy, ix + isz, iy + isz)).resize((192, 192), Image.Resampling.LANCZOS)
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
print(json.dumps({"assetCount": len(assets), "totalBytes": ui_meta["totalBytes"], "logoSize": [lw, lh]}, indent=2))
