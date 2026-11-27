#!/usr/bin/env python3
"""Compress static JPEGs (and optional palette PNGs) for 9-nine- REDMI Watch 5 Lightweight Edition."""
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageChops, ImageStat


def calc_psnr_and_luma(orig_img: Image.Image, comp_img: Image.Image):
    """Compare downscaled/re-encoded image back against original RGB dimensions."""
    a = orig_img.convert("RGB")
    b = comp_img.convert("RGB").resize(a.size, Image.Resampling.BICUBIC)
    diff = ImageChops.difference(a, b)
    rms = ImageStat.Stat(diff).rms
    mse = sum(r * r for r in rms) / 3.0
    psnr = 99.0 if mse == 0 else 10.0 * math.log10((255.0 * 255.0) / mse)
    return round(psnr, 2)


def compress_assets(
    src_dir: Path,
    dst_dir: Path,
    img_max: tuple[int, int],
    img_q: int,
    bg_max: tuple[int, int],
    bg_q: int,
    png_colors: int = 0,
):
    src_common = src_dir / "src/common"
    dst_common = dst_dir / "src/common"
    jpg_before = 0
    jpg_after = 0
    jpg_count = 0
    psnr_sum = 0.0

    # Static story/CG JPEGs inside sharded src/common/images/**
    for sp in sorted((src_common / "images").rglob("*.jpg")):
        rel = sp.relative_to(src_common)
        dp = dst_common / rel
        dp.parent.mkdir(parents=True, exist_ok=True)
        orig_bytes = sp.stat().st_size
        with Image.open(sp) as im0:
            rgb0 = im0.convert("RGB")
            work = rgb0.copy()
            work.thumbnail(img_max, Image.Resampling.LANCZOS)
            work.save(dp, "JPEG", quality=img_q, optimize=True, progressive=False, subsampling=2)
            with Image.open(dp) as im1:
                psnr_sum += calc_psnr_and_luma(rgb0, im1)
        jpg_before += orig_bytes
        jpg_after += dp.stat().st_size
        jpg_count += 1

    # Title BGs (ui/title-bg*.jpg)
    bg_before = 0
    bg_after = 0
    bg_count = 0
    for sp in sorted((src_common / "ui").glob("title-bg*.jpg")):
        dp = dst_common / "ui" / sp.name
        dp.parent.mkdir(parents=True, exist_ok=True)
        bg_before += sp.stat().st_size
        with Image.open(sp) as im0:
            rgb0 = im0.convert("RGB")
            work = rgb0.copy()
            work.thumbnail(bg_max, Image.Resampling.LANCZOS)
            work.save(dp, "JPEG", quality=bg_q, optimize=True, progressive=False, subsampling=2)
        bg_after += dp.stat().st_size
        bg_count += 1

    # Portrait bodies & face atlases (never change pixel dimensions!)
    png_before = 0
    png_after = 0
    png_quantized = 0
    png_files = sorted((src_common / "images").rglob("*.png")) + sorted((src_common / "faces").rglob("*.png"))
    for sp in png_files:
        rel = sp.relative_to(src_common)
        dp = dst_common / rel
        dp.parent.mkdir(parents=True, exist_ok=True)
        orig_raw = sp.read_bytes()
        png_before += len(orig_raw)
        if png_colors > 0:
            with Image.open(sp) as im0:
                rgba = im0.convert("RGBA")
                qimg = rgba.quantize(colors=png_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
                tmp = dp.with_suffix(".tmp.png")
                qimg.save(tmp, "PNG", optimize=True, compress_level=9)
                new_raw = tmp.read_bytes()
                tmp.unlink(missing_ok=True)
                if len(new_raw) < len(orig_raw):
                    dp.write_bytes(new_raw)
                    png_after += len(new_raw)
                    png_quantized += 1
                    continue
        dp.write_bytes(orig_raw)
        png_after += len(orig_raw)

    report = {
        "sourceDir": str(src_dir),
        "imgMax": list(img_max),
        "imgQuality": img_q,
        "bgMax": list(bg_max),
        "bgQuality": bg_q,
        "pngPaletteColors": png_colors,
        "staticJpegs": {
            "count": jpg_count,
            "beforeBytes": jpg_before,
            "afterBytes": jpg_after,
            "meanPsnrDb": round(psnr_sum / max(1, jpg_count), 2),
        },
        "titleBgs": {
            "count": bg_count,
            "beforeBytes": bg_before,
            "afterBytes": bg_after,
        },
        "portraitsAndFacesPng": {
            "count": len(png_files),
            "reencodedCount": png_quantized,
            "beforeBytes": png_before,
            "afterBytes": png_after,
        },
        "totalAssetsBeforeBytes": jpg_before + bg_before + png_before,
        "totalAssetsAfterBytes": jpg_after + bg_after + png_after,
    }
    rep_dir = dst_dir / "reports"
    rep_dir.mkdir(parents=True, exist_ok=True)
    (rep_dir / "lite-compression.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), "utf-8")
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", default=".")
    ap.add_argument("--img-w", type=int, required=True)
    ap.add_argument("--img-h", type=int, required=True)
    ap.add_argument("--img-q", type=int, required=True)
    ap.add_argument("--bg-w", type=int, required=True)
    ap.add_argument("--bg-h", type=int, required=True)
    ap.add_argument("--bg-q", type=int, required=True)
    ap.add_argument("--png-colors", type=int, default=0)
    args = ap.parse_args()
    res = compress_assets(
        Path(args.src).resolve(),
        Path(args.dst).resolve(),
        (args.img_w, args.img_h),
        args.img_q,
        (args.bg_w, args.bg_h),
        args.bg_q,
        args.png_colors,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
