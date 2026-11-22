"""Stop 0 extractor & decoder for 9-nine- Episodes 2, 3, and 4 (strictly non-adult, no-voice)."""
import collections
import json
import random
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

sys.path.insert(0, r"E:\Antigravity\nine-kokoiro-rw5\tools")
from nine_cx import (
    CxDecryptor,
    MASK32,
    detect_magic,
    read_xp3_index,
    stream_decrypt_entry,
)

PSB_TOOL = Path(r"E:\Antigravity\tools\downloads\FreeMote\PsbDecompile.exe")
EP1_PARAMS = Path(r"E:\Antigravity\nine-kokoiro-rw5\reports\stop0\nine_cx_params.json")

EPISODES = {
    "ep2": {
        "slug": "nine-sorairo-rw5",
        "pkg": "com.antigravity.nine_sorairo.rw5",
        "title": "9-nine- 天色天歌天籁音",
        "game_root": Path(r"G:\SteamLibrary\steamapps\common\9-nine-Episode 2"),
        "patch_root": Path(r"I:\galgame\补丁\9-nine-天色天歌天籁音"),
    },
    "ep3": {
        "slug": "nine-haruiro-rw5",
        "pkg": "com.antigravity.nine_haruiro.rw5",
        "title": "9-nine- 春色春恋春熙风",
        "game_root": Path(r"G:\SteamLibrary\steamapps\common\9-nine-Episode 3"),
        "patch_root": Path(r"I:\galgame\补丁\9-nine-春色春恋春熙风"),
    },
    "ep4": {
        "slug": "nine-yukiiro-rw5",
        "pkg": "com.antigravity.nine_yukiiro.rw5",
        "title": "9-nine- 雪色雪花雪之痕",
        "game_root": Path(r"G:\SteamLibrary\steamapps\common\9-nine-Episode 4"),
        "patch_root": Path(r"I:\galgame\补丁\9-nine-雪色雪花雪之痕"),
    },
}


def decode_krkr_text(data: bytes) -> str:
    if data.startswith(b"\xfe\xfe"):
        mode = data[2]
        assert data[3:5] == b"\xff\xfe", f"Unexpected SimpleCrypt BOM: {data[:5].hex()}"
        raw = data[5:]
        if len(raw) % 2 == 1:
            raw = raw[:-1]
        u16s = struct.unpack(f"<{len(raw)//2}H", raw)
        out = []
        for c in u16s:
            if mode == 0:
                if c >= 0x20:
                    c = c ^ (((c & 0xFE) << 8) ^ 1)
            elif mode == 1:
                c = ((c & 0xAAAA) >> 1) | ((c & 0x5555) << 1)
            elif mode == 2:
                if c >= 0x20:
                    c = (c - 1) & 0xFFFF
            out.append(c)
        return struct.pack(f"<{len(out)}H", *out).decode("utf-16-le", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    if data.startswith(b"\xff\xfe"):
        return data[2:].decode("utf-16-le", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    if data.startswith(b"\xef\xbb\xbf"):
        return data[3:].decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    for enc in ("utf-8", "cp932", "gbk"):
        try:
            return data.decode(enc).replace("\r\n", "\n").replace("\r", "\n")
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")


def run_psb_batch(files: list[Path]):
    for i in range(0, len(files), 25):
        batch = files[i : i + 25]
        res = subprocess.run([str(PSB_TOOL), *[str(p) for p in batch]], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            raise RuntimeError(f"PsbDecompile failed: {res.stdout}\n{res.stderr}")


def unpack_episode(ep_key: str):
    cfg = EPISODES[ep_key]
    work_root = Path(r"E:\Antigravity") / cfg["slug"]
    game_root: Path = cfg["game_root"]
    patch_root: Path = cfg["patch_root"]

    stop0_dir = work_root / "reports" / "stop0"
    ext_dir = work_root / "probe" / "extracted"
    dec_txt_dir = work_root / "probe" / "decoded_text"
    patch_dir = work_root / "probe" / "patch_unencrypted"
    patch_scn_dir = work_root / "probe" / "patch_scn_decoded"
    data_scn_dir = work_root / "probe" / "data_scn_decoded"
    uipsd_dir = work_root / "probe" / "uipsd_decoded"
    for d in (stop0_dir, ext_dir, dec_txt_dir, patch_dir, patch_scn_dir, data_scn_dir, uipsd_dir):
        d.mkdir(parents=True, exist_ok=True)

    params = json.loads(EP1_PARAMS.read_text("utf-8"))
    (stop0_dir / "nine_cx_params.json").write_text(json.dumps(params, indent=2), "utf-8")
    cx = CxDecryptor(params)

    name_map = {}
    summary = []
    pools = {}
    extract_arcs = {
        "data.xp3": lambda nm: True,
        "evimage.xp3": lambda nm: True,
        "fgimage.xp3": lambda nm: True,
        "video.xp3": lambda nm: Path(nm).name.lower() == "nine_op.mpg",
        "steam.xp3": lambda nm: True,
    }

    for arc in ("data.xp3", "evimage.xp3", "fgimage.xp3", "video.xp3", "steam.xp3"):
        ap = game_root / arc
        items, hnfn_count = read_xp3_index(ap)
        pred = extract_arcs[arc]
        real = [it for it in items if not it["isGarbage"]]
        ok_cnt = fail_cnt = extracted = 0
        arc_out = ext_dir / ap.stem
        entries_meta = []
        pools[arc] = []

        with ap.open("rb") as fh:
            for it in real:
                rel = (it["resolvedName"] or "").replace("\\", "/")
                entries_meta.append({
                    "index": it["index"],
                    "resolvedName": rel,
                    "origSize": it["origSize"],
                    "adlr": f"0x{it['adlr']:08x}",
                })
                pools[arc].append(it)
                if not pred(rel):
                    continue
                dst = arc_out / rel.lstrip("/")
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.exists() and dst.stat().st_size == it["origSize"]:
                    extracted += 1
                    ok_cnt += 1
                    continue
                with dst.open("wb") as out_fh:
                    calc, head = stream_decrypt_entry(fh, cx, it, out_fh)
                if calc == it["adlr"]:
                    ok_cnt += 1
                else:
                    fail_cnt += 1
                extracted += 1

        name_map[arc] = entries_meta
        summary.append({
            "archive": arc,
            "bytes": ap.stat().st_size,
            "realEntries": len(real),
            "hnfnCount": hnfn_count,
            "extractedCount": extracted,
            "adlerOk": ok_cnt,
            "adlerFail": fail_cnt,
        })
        assert fail_cnt == 0, f"Adler failure in {ep_key}/{arc}"

    # Verify 20 random entries across archives with live stream_decrypt_entry
    rng = random.Random(20261122)
    verify_list = []
    for arc in ("data.xp3", "evimage.xp3", "fgimage.xp3", "video.xp3"):
        picks = rng.sample(pools[arc], min(5, len(pools[arc])))
        with (game_root / arc).open("rb") as fh:
            for it in picks:
                calc, head = stream_decrypt_entry(fh, cx, it, None)
                magic, w, h = detect_magic(head)
                verify_list.append({
                    "archive": arc,
                    "index": it["index"],
                    "resolvedName": it["resolvedName"],
                    "adlerOk": calc == it["adlr"],
                    "magic": magic,
                })
    v_pass = sum(1 for x in verify_list if x["adlerOk"])
    assert v_pass == len(verify_list)

    # Extract patch unencrypted.xp3 (strictly ignore adult*)
    pxp3 = patch_root / "unencrypted.xp3"
    pitems, _ = read_xp3_index(pxp3)
    patch_scns = []
    with pxp3.open("rb") as fh:
        for it in pitems:
            if it["isGarbage"]:
                continue
            raw_nm = (it["rawName"] or "").replace("\\", "/")
            if "adult" in raw_nm.lower():
                continue
            buf = bytearray()
            for sflags, start, osz, asz in it["segs"]:
                fh.seek(start)
                chunk = fh.read(asz)
                buf.extend(zlib.decompress(chunk) if (sflags & 7) else chunk)
            raw = bytes(buf)
            if it["adlr"]:
                assert (zlib.adler32(raw) & MASK32) == it["adlr"], f"Patch adler fail {raw_nm}"
            else:
                assert len(raw) == it["origSize"], f"Patch size fail {raw_nm}"
            dst = patch_dir / raw_nm.lstrip("/")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(raw)
            if raw_nm.lower().endswith(".txt.scn"):
                sc_dst = patch_scn_dir / Path(raw_nm).name
                sc_dst.write_bytes(raw)
                if not (patch_scn_dir / (Path(raw_nm).name[:-4] + ".json")).exists():
                    patch_scns.append(sc_dst)
            elif raw_nm.lower().endswith(".tjs"):
                txt = decode_krkr_text(raw)
                out_t = dec_txt_dir / "data" / "main" / Path(raw_nm).name
                out_t.parent.mkdir(parents=True, exist_ok=True)
                out_t.write_text(txt, encoding="utf-8")

    # Decode SimpleCrypt / text metadata from data & fgimage
    for arc_name, base_dir in (("data", ext_dir / "data"), ("fgimage", ext_dir / "fgimage")):
        for f in base_dir.rglob("*"):
            if not f.is_file():
                continue
            rel = f.relative_to(base_dir)
            low = f.name.lower()
            if not any(low.endswith(ext) for ext in (".tjs", ".csv", ".txt", ".stand", ".sinfo", ".func", ".ini")):
                continue
            raw = f.read_bytes()
            if raw.startswith(b"TJS2100\x00"):
                continue
            txt = decode_krkr_text(raw)
            out_t = dec_txt_dir / arc_name / rel
            # Keep patch custom.tjs if already written there
            if arc_name == "data" and rel.as_posix().lower() == "main/custom.tjs" and out_t.exists():
                continue
            out_t.parent.mkdir(parents=True, exist_ok=True)
            out_t.write_text(txt, encoding="utf-8")

    # Decompile base data scn/*.txt.scn -> data_scn_decoded
    data_scns = []
    for f in sorted((ext_dir / "data" / "scn").glob("*.txt.scn")):
        sc_dst = data_scn_dir / f.name
        if not sc_dst.exists():
            shutil.copy2(f, sc_dst)
        if not (data_scn_dir / (f.name[:-4] + ".json")).exists():
            data_scns.append(sc_dst)

    # Decompile uipsd title.pimg + message_cn.pimg
    uipsd_jobs = []
    for pimg_src in (ext_dir / "data" / "uipsd" / "title.pimg", ext_dir / "data" / "uipsd" / "cn" / "message_cn.pimg"):
        if pimg_src.exists():
            dst = uipsd_dir / pimg_src.name
            shutil.copy2(pimg_src, dst)
            if not (uipsd_dir / (dst.stem + ".json")).exists():
                uipsd_jobs.append(dst)

    run_psb_batch(patch_scns)
    run_psb_batch(data_scns)
    run_psb_batch(uipsd_jobs)

    (stop0_dir / "name-map.json").write_text(json.dumps(name_map, ensure_ascii=False), "utf-8")
    (stop0_dir / "probed_archives_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), "utf-8")
    (stop0_dir / "verification_20_entries.json").write_text(
        json.dumps({"total": len(verify_list), "passed": v_pass, "entries": verify_list}, indent=2, ensure_ascii=False),
        "utf-8",
    )
    print(f"=== {ep_key} ({cfg['slug']}) DONE ===")
    print(json.dumps({"summary": summary, "verify20": f"{v_pass}/{len(verify_list)}", "patchScns": len(list(patch_scn_dir.glob('*.json')))}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    targets = sys.argv[1:] or ["ep2", "ep3", "ep4"]
    for t in targets:
        unpack_episode(t)
