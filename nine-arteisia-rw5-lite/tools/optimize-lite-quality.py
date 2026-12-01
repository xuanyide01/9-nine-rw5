#!/usr/bin/env python3
"""Single-generation lossless-sourced image quality optimizer for 9-nine- ARTEISIA Lite (< 4,000,000 B)."""
import io
import json
import zipfile
from pathlib import Path
from PIL import Image, ImageChops

LITE_ROOT = Path(__file__).resolve().parents[1]
STD_ROOT = LITE_ROOT.parent / "nine-arteisia-rw5"
EP = json.loads((LITE_ROOT / "episode.json").read_text("utf-8"))
EXT = STD_ROOT / "probe" / "extracted"

static_pngs: dict[str, Path] = {}
for label in ("data", "bgimage", "evimage"):
    for p in sorted((EXT / label).rglob("*.png")):
        static_pngs[p.stem.lower()] = p


def open_rgba(p: Path) -> Image.Image:
    return Image.open(p).convert("RGBA")


def build_title_bgs(bg_q: int = 92, bg_sub: int = 0) -> int:
    src = EXT / "data" / "image" / "title_bg.png"
    im = Image.open(src).convert("RGB")
    crop_w = round(im.height * 432 / 514)  # 908 for 1080p
    x0 = max(0, min(im.width - crop_w, EP["bgCropsX"][0]))
    out = im.crop((x0, 0, x0 + crop_w, im.height)).resize((432, 514), Image.Resampling.LANCZOS)
    dst = LITE_ROOT / "src" / "common" / "ui" / "title-bg1.jpg"
    out.save(dst, format="JPEG", optimize=True, quality=bg_q, subsampling=bg_sub)
    return dst.stat().st_size


def collect_lossless_portraits():
    """Composite all portrait bodies & expression atlases ONCE from decoded lossless TLGs."""
    plan = json.loads((STD_ROOT / "reports" / "stop1" / "portrait-plan.json").read_text("utf-8"))
    imap_before = json.loads((STD_ROOT / "reports" / "stop1" / "image-map-before-atlas.json").read_text("utf-8"))
    imap_lite = json.loads((LITE_ROOT / "converted" / "image-map.json").read_text("utf-8"))

    tlg_cache: dict[str, Image.Image] = {}

    def load_tlg(p_str: str) -> Image.Image:
        if p_str not in tlg_cache:
            if len(tlg_cache) > 160:
                tlg_cache.clear()
            tlg_cache[p_str] = open_rgba(Path(p_str))
        return tlg_cache[p_str]

    def composite(cw: int, ch: int, layers: list[dict]) -> Image.Image:
        canvas = Image.new("RGBA", (cw, ch))
        for lyr in layers:
            canvas.alpha_composite(load_tlg(lyr["png"]), (int(lyr["left"]), int(lyr["top"])))
        return canvas

    bodies_rgba: dict[str, Image.Image] = {}
    patches_rgba: dict[str, Image.Image] = {}

    for aid, m_std in imap_before.items():
        if not m_std.get("portrait"):
            continue
        dst_body_rel = m_std["src"].lstrip("/")
        raw_patch_rel = (m_std.get("patch") or "").lstrip("/")
        if dst_body_rel in bodies_rgba and (not raw_patch_rel or raw_patch_rel in patches_rgba):
            continue
        p = plan[aid]
        cw, ch = p["canvasW"], p["canvasH"]
        body_lyrs, face_lyrs = p["bodyLayers"], p["faceLayers"]
        full = composite(cw, ch, body_lyrs + face_lyrs)
        body = composite(cw, ch, body_lyrs)
        alpha_box = full.getbbox() or (0, 0, cw, ch)
        if p["isMascot"]:
            box = alpha_box
            target_h = 156
        else:
            max_crop = 810 if ch >= 1400 else 540
            crop_h = min(alpha_box[3] - alpha_box[1], max_crop)
            box = (alpha_box[0], alpha_box[1], alpha_box[2], alpha_box[1] + crop_h)
            target_h = 243
        full_crop, body_crop = full.crop(box), body.crop(box)
        w = min(432, max(1, round(full_crop.width * target_h / full_crop.height)))
        if dst_body_rel not in bodies_rgba:
            bodies_rgba[dst_body_rel] = body_crop.resize((w, target_h), Image.Resampling.LANCZOS)
        if face_lyrs and raw_patch_rel and raw_patch_rel not in patches_rgba:
            full_rs = full_crop.resize((w, target_h), Image.Resampling.LANCZOS)
            body_rs = bodies_rgba[dst_body_rel]
            diff = ImageChops.difference(full_rs, body_rs)
            bands = diff.split()
            mask = bands[0]
            for band in bands[1:]:
                mask = ImageChops.lighter(mask, band)
            pbox = mask.getbbox()
            if pbox:
                patches_rgba[raw_patch_rel] = full_rs.crop(pbox)

    atlas_canvases: dict[str, Image.Image] = {}
    for aid, m_std in imap_before.items():
        if not m_std.get("portrait") or not m_std.get("patch"):
            continue
        raw_patch_rel = m_std["patch"].lstrip("/")
        if raw_patch_rel not in patches_rgba:
            continue
        m_cur = imap_lite[aid]
        atlas_rel = m_cur["patch"].lstrip("/")
        px, py = m_cur["patchAtlas"][2], m_cur["patchAtlas"][3]
        if atlas_rel not in atlas_canvases:
            atlas_canvases[atlas_rel] = Image.new("RGBA", (256, 256))
        atlas_canvases[atlas_rel].paste(patches_rgba[raw_patch_rel], (px, py))

    return bodies_rgba, atlas_canvases


def write_quantized_portraits(bodies_rgba: dict[str, Image.Image], atlas_canvases: dict[str, Image.Image], body_colors: int, atlas_colors: int) -> tuple[int, int]:
    body_bytes = 0
    for rel, im in bodies_rgba.items():
        dst = LITE_ROOT / "src" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        qim = im.quantize(colors=body_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        qim.save(dst, format="PNG", optimize=True, compress_level=9)
        body_bytes += dst.stat().st_size

    atlas_bytes = 0
    for rel, canvas in atlas_canvases.items():
        dst = LITE_ROOT / "src" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        qim = canvas.quantize(colors=atlas_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        qim.save(dst, format="PNG", optimize=True, compress_level=9)
        atlas_bytes += dst.stat().st_size
    return body_bytes, atlas_bytes


def render_lossless_rgb(file: str, options: dict) -> Image.Image:
    low = file.lower()
    if low == "black":
        return Image.new("RGB", (1920, 1080), (0, 0, 0))
    if low == "white":
        return Image.new("RGB", (1920, 1080), (255, 255, 255))
    if low == "red":
        return Image.new("RGB", (1920, 1080), (185, 14, 22))
    if "color,0x" in low:
        hex_col = low.split("color,0x", 1)[1].split(",", 1)[0][:6]
        r, g, b = int(hex_col[0:2], 16), int(hex_col[2:4], 16), int(hex_col[4:6], 16)
        return Image.new("RGB", (1920, 1080), (r, g, b))
    im = open_rgba(static_pngs[low])
    for ov in (options or {}).get("overlays") or []:
        ov_low = ov.lower()
        if ov_low in static_pngs:
            ov_im = open_rgba(static_pngs[ov_low])
            if ov_im.size == im.size:
                im.alpha_composite(ov_im, (0, 0))
    bg_color = (255, 255, 255) if low == "white" else (0, 0, 0)
    rgb = Image.new("RGB", im.size, bg_color)
    rgb.paste(im, mask=im.getchannel("A"))
    return rgb


def collect_jpeg_sources() -> dict[Path, Image.Image]:
    imap = json.loads((STD_ROOT / "converted" / "image-map.json").read_text("utf-8"))
    sources = {}
    for v in imap.values():
        if v.get("portrait"):
            continue
        rel = v["src"].lstrip("/")
        if not rel.endswith(".jpg"):
            continue
        dst = LITE_ROOT / "src" / rel
        if dst not in sources:
            sources[dst] = render_lossless_rgb(v["original"]["file"], v["original"].get("options") or {})

    gal_raw = json.loads((STD_ROOT / "converted" / "gallery.json").read_text("utf-8"))
    for g in gal_raw:
        for var in g["variants"]:
            dst = LITE_ROOT / "src" / var["src"].lstrip("/")
            if dst.suffix == ".jpg" and dst not in sources:
                sources[dst] = render_lossless_rgb(var["name"], {})
    return sources


def encode_jpegs(sources: dict[Path, Image.Image], max_w: int, max_h: int, q: int, sub: int = 2) -> int:
    total = 0
    for dst, rgb in sources.items():
        w = rgb.copy()
        w.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
        w.save(dst, format="JPEG", optimize=True, quality=q, progressive=False, subsampling=sub)
        total += dst.stat().st_size
    return total


def main():
    bg_bytes = build_title_bgs(bg_q=92, bg_sub=0)
    print(f"Title BG1 encoded lossless->JPEG q92 4:4:4: {bg_bytes:,} B", flush=True)
    bodies_rgba, atlas_canvases = collect_lossless_portraits()
    print(f"Cached lossless portraits={len(bodies_rgba)}, atlases={len(atlas_canvases)}", flush=True)
    sources = collect_jpeg_sources()
    print(f"Cached lossless static JPEGs={len(sources)}", flush=True)

    common_dir = LITE_ROOT / "src" / "common"
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in common_dir.rglob("*"):
            if p.is_file() and p.relative_to(common_dir).parts[0] not in ("images", "faces"):
                zf.write(p, p.relative_to(LITE_ROOT / "src").as_posix())
    non_img_zip_bytes = len(zip_buf.getvalue()) + 65000
    target_img_face_budget = 3965000 - non_img_zip_bytes
    print(f"Estimated non-image ZIP bytes: {non_img_zip_bytes:,} -> portrait+face+jpg budget: {target_img_face_budget:,}", flush=True)

    tiers = [
        (128, 128, 304, 171, 52, 2),
        (112, 128, 288, 162, 54, 2),
        (112, 128, 288, 162, 50, 2),
        (96, 128, 288, 162, 52, 2),
        (96, 128, 272, 153, 56, 2),
        (96, 128, 272, 153, 52, 2),
        (96, 112, 272, 153, 50, 2),
        (96, 112, 256, 144, 58, 2),
        (96, 112, 256, 144, 54, 2),
        (80, 96, 256, 144, 56, 2),
        (80, 96, 256, 144, 50, 2),
        (64, 80, 256, 144, 50, 2),
    ]
    last_palette = None
    body_b = atlas_b = jpg_b = 0
    chosen = tiers[-1]
    for bc, ac, mw, mh, q, sub in tiers:
        if last_palette != (bc, ac):
            body_b, atlas_b = write_quantized_portraits(bodies_rgba, atlas_canvases, bc, ac)
            last_palette = (bc, ac)
        jpg_b = encode_jpegs(sources, mw, mh, q, sub)
        tot = body_b + atlas_b + jpg_b
        print(f"TRY pal=({bc},{ac}) static={mw}x{mh} q={q}: bodies={body_b:,} atlases={atlas_b:,} jpgs={jpg_b:,} total={tot:,} (budget {target_img_face_budget:,})", flush=True)
        chosen = (bc, ac, mw, mh, q, sub)
        if tot <= target_img_face_budget:
            break

    rep = {
        "titleBg1": {"width": 432, "height": 514, "q": 92, "subsampling": 0, "bytes": bg_bytes},
        "portraits": {"bodyColors": chosen[0], "atlasColors": chosen[1], "bodyBytes": body_b, "atlasBytes": atlas_b},
        "staticJpegs": {"count": len(sources), "maxW": chosen[2], "maxH": chosen[3], "q": chosen[4], "subsampling": chosen[5], "bytes": jpg_b},
        "nonImgZipEstBytes": non_img_zip_bytes,
        "totalImgFaceBytes": body_b + atlas_b + jpg_b,
        "budget": target_img_face_budget,
    }
    (LITE_ROOT / "reports" / "lite-quality.json").write_text(json.dumps(rep, indent=2), "utf-8")
    print(json.dumps(rep, indent=2), flush=True)


if __name__ == "__main__":
    main()
