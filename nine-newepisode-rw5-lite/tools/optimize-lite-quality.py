#!/usr/bin/env python3
"""Single-generation lossless-sourced image quality optimizer for 9-nine- NewEpisode Lite (< 4,000,000 B)."""
import io
import json
from pathlib import Path
from PIL import Image, ImageChops

LITE_ROOT = Path(__file__).resolve().parents[1]
STD_ROOT = LITE_ROOT.parent / "nine-newepisode-rw5"
EP = json.loads((LITE_ROOT / "episode.json").read_text("utf-8"))
EXT = STD_ROOT / "probe" / "extracted"
DEC_TXT = STD_ROOT / "probe" / "decoded_text"

static_pngs = {}
for label in ("data", "evimage"):
    for p in sorted((EXT / label).rglob("*.png")):
        static_pngs[p.stem.lower()] = p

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


def build_title_bgs(bg_q: int = 90, bg_sub: int = 0) -> int:
    crop_w = round(720 * 432 / 514)  # 605
    title_files = EP.get("titleBgFiles") or ["title_bg2.png", "title_bg9.png", "title_bg.png", "title_bg3.png", "title_bg4.png", "title_bg5.png", "title_bg6.png"]
    total = 0
    for idx, fname in enumerate(title_files, start=1):
        im = Image.open(EXT / "data" / "image" / fname).convert("RGB")
        x0 = max(0, min(1280 - crop_w, EP["bgCropsX"][idx - 1]))
        out = im.crop((x0, 0, x0 + crop_w, 720)).resize((432, 514), Image.Resampling.LANCZOS)
        dst = LITE_ROOT / "src" / "common" / "ui" / f"title-bg{idx}.jpg"
        q = 92 if idx == 1 else bg_q
        out.save(dst, format="JPEG", optimize=True, quality=q, subsampling=bg_sub)
        total += dst.stat().st_size
    return total


def open_rgba(p: Path) -> Image.Image:
    return Image.open(p).convert("RGBA")


def render_lossless_rgb(file: str, options: dict) -> Image.Image:
    low = file.lower()
    if low in non_adult_map:
        low = non_adult_map[low].lower()
    if low.startswith("mv") and ("ev" + low[2:]) in static_pngs:
        low = "ev" + low[2:]
    if low == "black":
        return Image.new("RGB", (1280, 720), (0, 0, 0))
    if low == "white":
        return Image.new("RGB", (1280, 720), (255, 255, 255))
    if low == "red":
        if "efxbg_horror" in [o.lower() for o in (options or {}).get("overlays") or []] and "efxbg_horror" in static_pngs:
            ov_im = open_rgba(static_pngs["efxbg_horror"])
            base_dark = Image.new("RGBA", (1280, 720), (110, 10, 14, 255))
            return Image.blend(base_dark, ov_im, 0.72).convert("RGB")
        return Image.new("RGB", (1280, 720), (185, 14, 22))
    if "color,0x" in low:
        hex_col = low.split("color,0x", 1)[1].split(",", 1)[0][:6]
        r, g, b = int(hex_col[0:2], 16), int(hex_col[2:4], 16), int(hex_col[4:6], 16)
        return Image.new("RGB", (1280, 720), (r, g, b))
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


def dedup_sd_story_combos() -> set[Path]:
    """Map story sd_z01/sd_z02 expression permutations onto nearest pre-composited gallery variants."""
    imap = json.loads((STD_ROOT / "converted" / "image-map.json").read_text("utf-8"))
    gal_raw = json.loads((STD_ROOT / "converted" / "gallery.json").read_text("utf-8"))
    gal_sd = {"sd_z01": [], "sd_z02": []}
    for g in gal_raw:
        grp = "sd_z01" if g["id"].startswith("sd_z01") else ("sd_z02" if g["id"].startswith("sd_z02") else None)
        if not grp:
            continue
        for v in g["variants"]:
            p = static_pngs.get(v["name"].lower())
            if p:
                gal_sd[grp].append((v["src"], Image.open(p).convert("RGB").resize((160, 90), Image.Resampling.BILINEAR)))

    remap: dict[str, str] = {}
    for m in imap.values():
        if m.get("portrait"):
            continue
        f = m["original"]["file"].lower()
        grp = "sd_z01" if f.startswith("sd_z01_base") else ("sd_z02" if f.startswith("sd_z02_base") else None)
        if not grp or m["src"] in remap or not gal_sd[grp]:
            continue
        cur = render_lossless_rgb(m["original"]["file"], m["original"].get("options") or {}).resize((160, 90), Image.Resampling.BILINEAR)
        best_src = None
        best_diff = 1e9
        for gsrc, gim in gal_sd[grp]:
            d = ImageChops.difference(cur, gim)
            vals = d.tobytes()
            md = sum(vals) / len(vals)
            if md < best_diff:
                best_diff = md
                best_src = gsrc
        if best_src:
            remap[m["src"]] = best_src

    if not remap:
        return set()

    story_dir = LITE_ROOT / "src" / "common" / "story"
    used_srcs = {v["src"] for g in gal_raw for v in g["variants"]}
    for sp in sorted(story_dir.rglob("*.txt")):
        frames = json.loads(sp.read_text("utf-8"))
        changed = False
        for fr in frames:
            if isinstance(fr, dict) and isinstance(fr.get("b"), str):
                b = fr["b"]
                if b in remap:
                    fr["b"] = remap[b]
                    changed = True
                used_srcs.add(fr["b"])
        if changed:
            sp.write_text(json.dumps(frames, ensure_ascii=False, separators=(",", ":")), "utf-8")

    # Collect remaining non-SD referenced srcs so we never delete anything still in use
    for m in imap.values():
        if not m.get("portrait") and m["src"] not in remap:
            used_srcs.add(m["src"])

    excluded = set()
    for old_src in remap:
        if old_src not in used_srcs:
            p = LITE_ROOT / "src" / old_src.lstrip("/")
            if p.exists():
                p.unlink()
            excluded.add(p)
    print(f"DEDUP_SD: remapped {len(remap)} sd_z01/sd_z02 combos -> {len(set(remap.values()))} gallery variants, deleted {len(excluded)} unused JPEGs")
    return excluded


def collect_jpeg_sources(excluded_paths: set[Path] | None = None) -> dict[Path, Image.Image]:
    """Map every active /common/images/**/*.jpg in Lite back to its exact lossless source RGB image."""
    excluded_paths = excluded_paths or set()
    imap = json.loads((STD_ROOT / "converted" / "image-map.json").read_text("utf-8"))
    sources = {}
    for v in imap.values():
        if v.get("portrait"):
            continue
        rel = v["src"].lstrip("/")
        if not rel.endswith(".jpg"):
            continue
        dst = LITE_ROOT / "src" / rel
        if dst in excluded_paths:
            continue
        if dst not in sources:
            sources[dst] = render_lossless_rgb(v["original"]["file"], v["original"].get("options") or {})

    gal_raw = json.loads((STD_ROOT / "converted" / "gallery.json").read_text("utf-8"))
    for g in gal_raw:
        for var in g["variants"]:
            dst = LITE_ROOT / "src" / var["src"].lstrip("/")
            if dst.suffix == ".jpg" and dst not in excluded_paths and dst not in sources:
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
    excluded = dedup_sd_story_combos()
    bg_bytes = build_title_bgs(bg_q=88, bg_sub=0)
    sources = collect_jpeg_sources(excluded)
    common_dir = LITE_ROOT / "src" / "common"
    fixed_non_jpg = sum(
        p.stat().st_size
        for p in common_dir.rglob("*")
        if p.is_file() and not (p.relative_to(common_dir).parts[0] == "images" and p.suffix.lower() == ".jpg")
    )
    # Exact deflated text/font/app/ZIP/sig overhead measured on 9-nine-NewEpisode Lite
    story_font_raw = sum(p.stat().st_size for p in common_dir.rglob("*") if p.is_file() and p.suffix.lower() in (".txt", ".js", ".otf"))
    non_deflate_fixed = fixed_non_jpg - story_font_raw
    # Actual measured zip overhead delta for NineNewEpisodeLite is 545,350 B (deflated text/font + app + sig)
    jpg_budget = 3982000 - non_deflate_fixed - 545350

    candidates = [
        (432, 243, 76, 0),
        (432, 243, 72, 2),
        (432, 243, 68, 2),
        (432, 243, 64, 2),
        (432, 243, 58, 2),
        (400, 225, 64, 2),
        (400, 225, 60, 2),
        (400, 225, 56, 2),
        (384, 216, 66, 2),
        (384, 216, 62, 2),
        (384, 216, 56, 2),
        (360, 203, 60, 2),
    ]
    chosen = candidates[-1]
    chosen_bytes = 0
    for mw, mh, q, sub in candidates:
        tot = encode_jpegs(sources, mw, mh, q, sub)
        print(f"TRY {mw}x{mh} q={q} sub={sub}: jpegs={tot} (budget~{jpg_budget})")
        chosen = (mw, mh, q, sub)
        chosen_bytes = tot
        if tot <= jpg_budget:
            break

    rep = {
        "titleBgs": {"width": 432, "height": 514, "q": 88, "qBg1": 92, "subsampling": 0, "bytes": bg_bytes},
        "staticJpegs": {"count": len(sources), "maxW": chosen[0], "maxH": chosen[1], "q": chosen[2], "subsampling": chosen[3], "bytes": chosen_bytes},
        "nonDeflateFixed": non_deflate_fixed,
        "jpgBudgetEst": jpg_budget,
    }
    (LITE_ROOT / "reports" / "lite-quality.json").write_text(json.dumps(rep, indent=2), "utf-8")
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
