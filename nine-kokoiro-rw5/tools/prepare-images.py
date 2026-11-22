"""Build watch-sized base images (BG, EV CG, SD CG, portrait bodies & face patches) and gallery for 9-nine- RW5."""
import hashlib
import io
import json
import os
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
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
# 256-color palette per character portrait maximizes sharpness within the 10 MB total RPK cap
PORTRAIT_COLORS = int(os.environ.get("NINE_PORTRAIT_COLORS", "256"))

# Index static PNGs by stem (prefer evimage -> bgimage -> data)
static_pngs: dict[str, tuple[str, Path]] = {}
for label, folder in (
    ("data", ROOT / "probe" / "extracted" / "data"),
    ("evimage", ROOT / "probe" / "extracted" / "evimage"),
):
    for p in sorted(folder.rglob("*.png")):
        stem = p.stem.lower()
        static_pngs[stem] = (f"{label}:{p.relative_to(folder).as_posix()}", p)

asi_sheet_path = TLG_OUT / "evimage" / "sd_m01_asi.png"
asi_sheet = Image.open(asi_sheet_path).convert("RGBA") if asi_sheet_path.exists() else None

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
        im = opened(Path(lyr["png"]))
        canvas.alpha_composite(im, (int(lyr["left"]), int(lyr["top"])))
    return canvas


def render_portrait(aid: str):
    plan = PORTRAIT_PLAN[aid]
    cw, ch = plan["canvasW"], plan["canvasH"]
    body_layers = plan["bodyLayers"]
    face_layers = plan["faceLayers"]
    all_layers = body_layers + face_layers

    full = composite_layers((cw, ch), all_layers)
    body = composite_layers((cw, ch), body_layers)

    # Tight non-empty bbox across body+face
    alpha_box = full.getbbox()
    if alpha_box is None:
        alpha_box = (0, 0, cw, ch)

    if plan["isMascot"]:
        box = alpha_box
        target_h = 156
    else:
        # Half-body chest/waist crop (~540px of 1080px height at level 3)
        crop_h = min(alpha_box[3] - alpha_box[1], 540)
        box = (alpha_box[0], alpha_box[1], alpha_box[2], alpha_box[1] + crop_h)
        target_h = 243

    full_crop = full.crop(box)
    body_crop = body.crop(box)
    w = min(432, max(1, round(full_crop.width * target_h / full_crop.height)))
    full_rs = full_crop.resize((w, target_h), Image.Resampling.LANCZOS)
    body_rs = body_crop.resize((w, target_h), Image.Resampling.LANCZOS)

    if not face_layers:
        return full_rs, None, None, list(box)

    diff = ImageChops.difference(full_rs, body_rs)
    bands = diff.split()
    mask = bands[0]
    for band in bands[1:]:
        mask = ImageChops.lighter(mask, band)
    patchbox = mask.getbbox()
    patch = full_rs.crop(patchbox) if patchbox else None
    return body_rs, patch, patchbox, list(box)


def render_static(file: str, options: dict | None = None):
    low = file.lower()
    if low == "black":
        return Image.new("RGBA", (1280, 720), (0, 0, 0, 255)), {"source": "solid black"}
    if low == "white":
        return Image.new("RGBA", (1280, 720), (255, 255, 255, 255)), {"source": "solid white"}
    if low not in static_pngs:
        raise ValueError(f"Unresolved static resource: {file}")
    src_tag, p = static_pngs[low]
    im = opened(p).copy()
    asi_mode = (options or {}).get("asi")
    if asi_mode and asi_sheet is not None and low.startswith("sd_m01"):
        y0 = 0 if int(asi_mode) == 1 else 720
        legs = asi_sheet.crop((0, y0, 1280, y0 + 720))
        im.alpha_composite(legs, (0, 0))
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
max_patch_w = 0
max_patch_h = 0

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
        mapping[aid] = {
            "src": store(im, fmt),
            "width": im.width,
            "height": im.height,
            "portrait": isportrait,
            "original": req,
            **detail,
        }
    except Exception as err:
        failures.append({"asset": aid, "request": req, "error": str(err)})

# Build complete gallery (cglist.csv + sdcglist.csv = 22 groups, 73 variants)
src_by_file = {}
for v in mapping.values():
    if not v["portrait"]:
        src_by_file[v["original"]["file"].lower()] = v["src"]

gallery_groups = []
for csv_rel, default_sec in (("data/main/cglist.csv", "part1"), ("data/main/sdcglist.csv", "sd")):
    section = default_sec
    for ln in (DEC_TXT / csv_rel).read_text("utf-8").splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith(":,"):
            section = s[2:].strip()
            continue
        parts = [x.strip() for x in s.split(",") if x.strip()]
        if len(parts) < 2:
            continue
        thumb = parts[0]
        variants = []
        seen_src = set()
        for raw_item in parts[1:]:
            if "|" in raw_item:
                cg_name, asi_tag = raw_item.split("|", 1)
                asi_num = 1 if asi_tag.endswith("1") else 2
                im, _ = render_static(cg_name, {"asi": asi_num})
                src = store(static_to_jpeg(im), "JPEG")
            else:
                cg_name = raw_item
                src = src_by_file.get(cg_name.lower())
                if not src:
                    im, _ = render_static(cg_name, {})
                    src = store(static_to_jpeg(im), "JPEG")
            if src not in seen_src:
                seen_src.add(src)
                variants.append({"name": cg_name, "src": src})
        if variants:
            gallery_groups.append({
                "id": thumb.removeprefix("thum_").lower(),
                "thumb": thumb,
                "section": section,
                "variants": variants,
            })

(ROOT / "converted" / "image-map.json").write_text(
    json.dumps(mapping, ensure_ascii=False, separators=(",", ":")), "utf-8"
)
(ROOT / "reports" / "stop1" / "image-failures.json").write_text(
    json.dumps(failures, ensure_ascii=False, indent=2), "utf-8"
)
(ROOT / "converted" / "gallery.json").write_text(
    json.dumps(gallery_groups, ensure_ascii=False, indent=2), "utf-8"
)
compact_gallery = [
    {"id": g["id"], "section": g["section"], "variants": [x["src"] for x in g["variants"]]}
    for g in gallery_groups
]
(ROOT / "src" / "common" / "gallery.txt").write_text(
    json.dumps(compact_gallery, ensure_ascii=False, separators=(",", ":")), "utf-8"
)

report = {
    "requested": len(REQUESTS),
    "mapped": len(mapping),
    "uniqueFilesBeforeAtlas": len(byhash),
    "imageBytesBeforeAtlas": bytes_total,
    "unresolved": len(failures),
    "galleryGroups": len(gallery_groups),
    "galleryVariants": sum(len(g["variants"]) for g in gallery_groups),
    "maxPatchSize": [max_patch_w, max_patch_h],
    "jpegQuality": JPEG_QUALITY,
    "portraitColors": PORTRAIT_COLORS,
}
(ROOT / "reports" / "stop1" / "images.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), "utf-8"
)
print(json.dumps(report, ensure_ascii=False, indent=2))
if failures:
    raise SystemExit(2)
