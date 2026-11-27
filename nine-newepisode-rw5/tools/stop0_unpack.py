"""Stop 0 extractor & decoder for 9-nine- NewEpisode (strictly non-adult, no-voice)."""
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

ROOT = Path(__file__).resolve().parents[1]
GAME_ROOT = Path(r"G:\SteamLibrary\steamapps\common\9-nine-NewEpisode")
PSB_TOOL = Path(r"D:\codex\移植项目\shinuyakata-rw5\研究\FreeMote\PsbDecompile.exe")


def extract_cx_params_from_exe(exe_path: Path) -> dict:
    exe = exe_path.read_bytes()
    gmod = zlib.decompressobj().decompress(exe[0x2F1150 : 0x2F1150 + 120000])
    p = 0xD7B8
    blobs = {}
    while p < len(gmod):
        z = gmod.find(b"\0", p)
        if z == p:
            break
        name = gmod[p:z].decode("ascii")
        sz = struct.unpack_from("<H", gmod, z + 1)[0]
        blobs[name] = gmod[z + 3 : z + 3 + sz]
        p = z + 3 + sz
    pr, tr = blobs["PARAMS"], blobs["TABLE"]
    cb_inv = [(~x) & MASK32 for x in struct.unpack("<1024I", tr[:4096])]
    return {
        "mask": (pr[19] << 8) | pr[18],
        "offset": (pr[21] << 8) | pr[20],
        "prologOrder": [2, 1, 0],
        "oddBranchOrder": [5, 3, 4, 2, 0, 1],
        "evenBranchOrder": [4, 5, 6, 2, 3, 0, 7, 1],
        "controlBlock": cb_inv,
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


def unpack_newepisode():
    stop0_dir = ROOT / "reports" / "stop0"
    ext_dir = ROOT / "probe" / "extracted"
    dec_txt_dir = ROOT / "probe" / "decoded_text"
    patch_dir = ROOT / "probe" / "patch_unencrypted"
    patch_scn_dir = ROOT / "probe" / "patch_scn_decoded"
    data_scn_dir = ROOT / "probe" / "data_scn_decoded"
    uipsd_dir = ROOT / "probe" / "uipsd_decoded"
    for d in (stop0_dir, ext_dir, dec_txt_dir, patch_dir, patch_scn_dir, data_scn_dir, uipsd_dir):
        d.mkdir(parents=True, exist_ok=True)

    params = extract_cx_params_from_exe(GAME_ROOT / "nine_newEP.exe")
    (stop0_dir / "nine_cx_params.json").write_text(json.dumps(params, indent=2), "utf-8")
    cx = CxDecryptor(params)

    name_map = {}
    summary = []
    pools = {}
    extract_arcs = {
        "data.xp3": lambda nm: True,
        "evimage.xp3": lambda nm: True,
        "fgimage.xp3": lambda nm: True,
        "video.xp3": lambda nm: Path(nm).name.lower() == "nine5_ed.mpg",
    }

    for arc, pred in extract_arcs.items():
        ap = GAME_ROOT / arc
        items, hnfn_count = read_xp3_index(ap)
        real = []
        for it in items:
            if it["isGarbage"]:
                continue
            rel = (it["resolvedName"] or it["rawName"] or "").replace("\\", "/")
            if rel.startswith("$$$") or it["isDecoy"]:
                continue
            it["resolvedName"] = rel
            real.append(it)

        ok_cnt = fail_cnt = extracted = 0
        arc_out = ext_dir / ap.stem
        entries_meta = []
        pools[arc] = []

        with ap.open("rb") as fh:
            for it in real:
                rel = it["resolvedName"]
                entries_meta.append({
                    "index": it["index"],
                    "resolvedName": rel,
                    "origSize": it["origSize"],
                    "adlr": f"0x{it['adlr']:08x}",
                })
                pools[arc].append(it)
                if not pred(rel):
                    continue
                if "adult" in rel.lower():
                    continue
                dst = arc_out / rel.lstrip("/")
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.exists() and dst.stat().st_size == it["origSize"]:
                    extracted += 1
                    ok_cnt += 1
                    continue
                with dst.open("wb") as out_fh:
                    calc, _head = stream_decrypt_entry(fh, cx, it, out_fh)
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
        assert fail_cnt == 0, f"Adler failure in {arc}: {fail_cnt}"

    # Verify 20 random entries across archives with live stream_decrypt_entry
    rng = random.Random(20261127)
    verify_list = []
    for arc in ("data.xp3", "evimage.xp3", "fgimage.xp3", "video.xp3"):
        cands = [it for it in pools[arc] if it["origSize"] < 15 * 1024 * 1024] or pools[arc]
        picks = rng.sample(cands, min(5, len(cands)))
        with (GAME_ROOT / arc).open("rb") as fh:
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

    # Extract Steam unencrypted.xp3 (Official Simplified Chinese scripts + custom.tjs + syslangtext_cn.ini)
    pxp3 = GAME_ROOT / "unencrypted.xp3"
    pitems, _ = read_xp3_index(pxp3)
    patch_scns = []
    with pxp3.open("rb") as fh:
        for it in pitems:
            if it["isGarbage"]:
                continue
            raw_nm = (it["rawName"] or "").replace("\\", "/")
            if "adult" in raw_nm.lower() or raw_nm.startswith("$$$"):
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
    print(json.dumps({
        "summary": summary,
        "verify20": f"{v_pass}/{len(verify_list)}",
        "patchScns": len(list(patch_scn_dir.glob("*.json"))),
        "dataScns": len(list(data_scn_dir.glob("*.json"))),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    unpack_newepisode()
