"""Pack compiled 9-nine- story nodes into <=20 KiB compact delta chunks + lean src/common/graph.js."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORY_DIR = ROOT / "src" / "common" / "story"
STORY_DIR.mkdir(parents=True, exist_ok=True)
(ROOT / "reports" / "stop1").mkdir(parents=True, exist_ok=True)

for old in STORY_DIR.rglob("*"):
    if old.is_file():
        old.unlink()

graph = json.loads((ROOT / "converted" / "graph.json").read_text("utf-8"))
gal_p = ROOT / "src" / "common" / "gallery.txt"
if gal_p.exists():
    graph["galleryGroups"] = len(json.loads(gal_p.read_text("utf-8")))
images = json.loads((ROOT / "converted" / "image-map.json").read_text("utf-8"))

XPOS_FALLBACK = {
    "左奥": -600, "左前３": -450, "左端": -350, "左": -250, "左中": -180,
    "中": 0, "前": 0, "手前": 0, "目前": 0, "奥": 0,
    "右中": 180, "右": 250, "右端": 350, "右前３": 450, "右奥": 600,
}
# Keep <= 20 KiB per chunk (spec limit <= 28 KiB) to minimize QuickApp JSON parse heap spikes under 10 MB RAM
CHUNK_LIMIT = int(os.environ.get("NINE_CHUNK_BYTES", "20480"))


def dump(x) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def encode_chunk_frame(f, prev_bg, prev_sp):
    if f.get("kind") == "op":
        return {"kind": "op"}, prev_bg, prev_sp
    bg = f["bg"]
    sp = f["sp"]
    obj = {}
    if f["s"]:
        obj["s"] = f["s"]
    if f["t"]:
        obj["t"] = f["t"]
    if prev_bg is None or bg != prev_bg:
        obj["b"] = bg
    if prev_sp is None:
        if sp:
            obj["p"] = sp
    elif sp != prev_sp:
        obj["p"] = sp
    return obj, bg, sp


def main():
    missing = []
    record_count = 0
    largest = 0
    chunks = 0

    for key, n in graph["nodes"].items():
        raw = json.loads((ROOT / "converted" / f"{key}.json").read_text("utf-8"))
        frames = []
        for f in raw:
            if f.get("kind") == "op":
                frames.append({"kind": "op"})
                continue
            a = f["art"]
            bg = images.get(a["background"])
            if not bg:
                missing.append(a["background"])
                continue
            raw_sprites = []
            for s in a.get("sprites", []):
                im = images.get(s["asset"])
                if not im:
                    missing.append(s["asset"])
                    continue
                w = round(im["width"])
                stage_x = float(s["x"]) if "x" in s else float(XPOS_FALLBACK.get(s.get("position"), 0))
                raw_sprites.append((s, im, w, stage_x))

            # 9-nine- uses 1280px PC stage width (xpos typically +-250 or +-380..400).
            # Map symmetrically onto 432px watch canvas keeping all portraits cleanly inside bounds.
            stage_denom = 1280.0 / 1.15 if len(raw_sprites) == 3 else 1280.0
            max_w = max((w for _, _, w, _ in raw_sprites), default=0)
            edge_pad = (30.0 if max_w >= 380 else 22.0) if len(raw_sprites) == 3 else 16.0
            centers = [216.0 + sx * 432.0 / stage_denom for _, _, _, sx in raw_sprites]
            if len(raw_sprites) >= 2:
                safe_l = [max(56.0, w / 2.0 - edge_pad) for _, _, w, _ in raw_sprites]
                safe_r = [min(376.0, 432.0 - w / 2.0 + edge_pad) for _, _, w, _ in raw_sprites]
                mid = (min(centers) + max(centers)) / 2.0
                if abs(mid - 216.0) < 25.0:
                    mid = 216.0
                k = 1.0
                for c, sl, sr in zip(centers, safe_l, safe_r):
                    dc = c - mid
                    if dc < 0 and c < sl and (mid - sl) > 0:
                        k = min(k, (mid - sl) / (-dc))
                    elif dc > 0 and c > sr and (sr - mid) > 0:
                        k = min(k, (sr - mid) / dc)
                k = max(0.35, min(1.0, k))
                centers = [max(sl, min(sr, mid + (c - mid) * k)) for c, sl, sr in zip(centers, safe_l, safe_r)]
            elif len(raw_sprites) == 1:
                w0 = raw_sprites[0][2]
                sl0 = max(64.0, w0 / 2.0 - 16.0)
                sr0 = min(368.0, 432.0 - w0 / 2.0 + 16.0)
                centers[0] = max(sl0, min(sr0, centers[0]))

            sprites = []
            for (s, im, w, _), center in zip(raw_sprites, centers):
                left = round(center - w / 2.0)
                top = 4 if im["height"] >= 200 else (243 - im["height"])
                op_val = round(s.get("opacity", 255) / 255, 3)
                op_compact = None if op_val == 1 else op_val
                if im.get("patch"):
                    x, y, pw, ph = im["patchRect"]
                    atlas = im.get("patchAtlas", [pw, ph, 0, 0])
                    sprites.append([
                        im["src"], w, left, op_compact,
                        im["patch"],
                        pw, ph,
                        left + x, top + y,
                        atlas[0], atlas[1],
                        -atlas[2], -atlas[3],
                        im["height"],
                    ])
                elif op_compact is not None:
                    sprites.append([im["src"], w, left, op_compact, None, 0, 0, 0, 0, 0, 0, 0, 0, im["height"]])
                else:
                    sprites.append([im["src"], w, left, None, None, 0, 0, 0, 0, 0, 0, 0, 0, im["height"]])
            # Trim trailing default fields to keep chunk JSON ultra-compact
            compact_sp = []
            for row in sprites:
                if row[4] is None:
                    if row[13] == 243:
                        compact_sp.append(row[:4] if row[3] is not None else row[:3])
                    else:
                        compact_sp.append(row)
                else:
                    compact_sp.append(row)
            frames.append({
                "s": f.get("speaker", ""),
                "t": f.get("text", ""),
                "bg": bg["src"],
                "sp": compact_sp,
            })
            record_count += 1

        n["chunks"] = []
        part = []
        size = 2
        prev_bg = None
        prev_sp = None

        def flush():
            nonlocal chunks, largest, part, size, prev_bg, prev_sp
            if not part:
                return
            rel = f"{chunks // 48:02d}/{chunks % 48:02d}.txt"
            out_p = STORY_DIR / rel
            out_p.parent.mkdir(parents=True, exist_ok=True)
            text = dump(part)
            out_p.write_text(text, "utf-8")
            largest = max(largest, len(text.encode("utf-8")))
            n["chunks"].append({"file": rel, "count": len(part)})
            chunks += 1
            part = []
            size = 2
            prev_bg = None
            prev_sp = None

        for f in frames:
            enc, next_bg, next_sp = encode_chunk_frame(f, prev_bg, prev_sp)
            b = len(dump(enc).encode("utf-8")) + 1
            if size + b > CHUNK_LIMIT and part:
                flush()
                enc, next_bg, next_sp = encode_chunk_frame(f, None, None)
                b = len(dump(enc).encode("utf-8")) + 1
            part.append(enc)
            size += b
            prev_bg = next_bg
            prev_sp = next_sp
        flush()

    assert not missing, f"Missing image map entries: {missing[:5]}"

    lean_nodes = {}
    for nid, n in graph["nodes"].items():
        ln = {
            "title": n["title"],
            "chapter": n["chapter"],
            "count": n["count"],
        }
        if n.get("ops"):
            ln["ops"] = n["ops"]
        if n.get("effects"):
            ln["effects"] = n["effects"]
        if n.get("nexts"):
            ln["nexts"] = n["nexts"]
        if n.get("choices"):
            ln["choices"] = n["choices"]
        if n.get("complete"):
            ln["complete"] = n["complete"]
        if n.get("chunks"):
            ln["chunks"] = n["chunks"]
        lean_nodes[nid] = ln

    lean_graph = {
        "version": graph["version"],
        "start": graph["start"],
        "galleryGroups": graph.get("galleryGroups", 0),
        "endings": graph["endings"],
        "chapters": graph["chapters"],
        "nodes": lean_nodes,
        "migrations": graph.get("migrations", {}),
    }

    graph_js = "export const GRAPH = " + dump(lean_graph) + ";\n"
    (ROOT / "src" / "common" / "graph.js").write_text(graph_js, "utf-8")

    summary = {
        "nodes": len(lean_nodes),
        "records": record_count,
        "chunks": chunks,
        "chunkLimitBytes": CHUNK_LIMIT,
        "largestChunkBytes": largest,
        "graphJsBytes": len(graph_js.encode("utf-8")),
    }
    (ROOT / "reports" / "stop1" / "story-chunks.json").write_text(json.dumps(summary, indent=2), "utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
