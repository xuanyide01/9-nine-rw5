"""Build watch-sized base images (BG, EV CG, SD CG, portrait bodies & face patches) and gallery."""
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

JPEG_QUALITY = int(os.environ.get("NINE_JPEG_QUALITY", "65"))
JPEG_SUBSAMPLING = int(os.environ.get("NINE_JPEG_SUBSAMPLING", "2"))
PORTRAIT_COLORS = int(os.environ.get("NINE_PORTRAIT_COLORS", "256"))

static_pngs: dict[str, tuple[str, Path]] = {}
for label, folder in (
    ("data", ROOT / "probe" / "extracted" / "data"),
    ("bgimage", ROOT / "probe" / "extracted" / "bgimage"),
    ("evimage", ROOT / "probe" / "extracted" / "evimage"),
):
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
        max_crop = 810 if ch >= 1400 else 540
        crop_h = min(alpha_box[3] - alpha_box[1], max_crop)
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
        if "efxbg_horror" in [o.lower() for o in (options or {}).get("overlays") or []] and "efxbg_horror" in static_pngs:
            ov_im = opened(static_pngs["efxbg_horror"][1]).copy()
            base_dark = Image.new("RGBA", (1280, 720), (110, 10, 14, 255))
            return Image.blend(base_dark, ov_im, 0.72), {"source": "solid red + efxbg_horror"}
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
    for ov in (options or {}).get("overlays") or []:
        ov_low = ov.lower()
        if ov_low in static_pngs:
            ov_im = opened(static_pngs[ov_low][1])
            if ov_im.size == im.size:
                im.alpha_composite(ov_im, (0, 0))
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
seen_gallery_ids = set()
skipped_r18_gallery = []

for csv_rel, default_sec in (("data/main/cglist.csv", "part1"), ("data/main/sdcglist.csv", "sd")):
    section = default_sec
    for ln in (DEC_TXT / csv_rel).read_text("utf-8").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith(":"):
            if "," in s:
                section = s.split(",")[1].strip() or "sd"
            else:
                section = "sd"
            continue
        parts = [x.strip(' "\t') for x in s.split(",") if x.strip(' "\t')]
        if len(parts) < 2:
            continue
        thumb = parts[0]
        gid = thumb.removeprefix("thum_").lower()
        if gid in seen_gallery_ids:
            continue
        variants = []
        seen_src = set()
        for raw_item in parts[1:]:
            raw_item = raw_item.split("?", 1)[0].strip()
            if not raw_item:
                continue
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
            seen_gallery_ids.add(gid)
            gallery_groups.append({"id": gid, "thumb": thumb, "section": section, "variants": variants})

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
