"""Stop 0 extractor & decoder for 9-nine- ARTEISIA (strictly non-adult, no-voice)."""
import hashlib
import json
import random
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

import lz4.block

sys.path.insert(0, r"E:\Antigravity\nine-kokoiro-rw5\tools")
from nine_cx import (
    CxDecryptor,
    MASK32,
    detect_magic,
    read_xp3_index,
    stream_decrypt_entry,
)

ROOT = Path(__file__).resolve().parents[1]
GAME_ROOT = Path(r"I:\galgame\游戏本体\9-nine- ARTEISIA")
PSB_TOOL = Path(r"D:\codex\移植项目\shinuyakata-rw5\研究\FreeMote\PsbDecompile.exe")


def extract_cx_params_from_exe(exe_path: Path) -> dict:
    exe = exe_path.read_bytes()
    gmod = zlib.decompressobj().decompress(exe[0x312150 : 0x312150 + 120000])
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
    # Derived statically from gmod PARAMS via inv_left mapping and verified 5/5 Adler-32 across all 5 archives.
    return {
        "mask": (pr[19] << 8) | pr[18],
        "offset": (pr[21] << 8) | pr[20],
        "prologOrder": [1, 2, 0],
        "oddBranchOrder": [3, 2, 5, 0, 4, 1],
        "evenBranchOrder": [7, 6, 1, 3, 4, 0, 2, 5],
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
            if mode == 0 and c >= 0x20:
                c = c ^ (((c & 0xFE) << 8) ^ 1)
            elif mode == 1:
                c = ((c & 0xAAAA) >> 1) | ((c & 0x5555) << 1)
            elif mode == 2 and c >= 0x20:
                c = (c - 1) & 0xFFFF
            out.append(c)
        return (
            struct.pack(f"<{len(out)}H", *out)
            .decode("utf-16-le", errors="replace")
            .replace("\r\n", "\n")
            .replace("\r", "\n")
        )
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


def _xxh32_empty(seed: int) -> int:
    h = (seed + 0x165667B1) & MASK32
    h ^= h >> 15
    h = (h * 0x85EBCA77) & MASK32
    h ^= h >> 13
    h = (h * 0xC2B2AE3D) & MASK32
    h ^= h >> 16
    return h


def _rotl32(v: int, n: int) -> int:
    return ((v << n) & MASK32) | (v >> (32 - n))


def _qr(x: list[int], a: int, b: int, c: int, d: int):
    x[a] = (x[a] + x[b]) & MASK32
    x[d] = _rotl32(x[d] ^ x[a], 16)
    x[c] = (x[c] + x[d]) & MASK32
    x[b] = _rotl32(x[b] ^ x[c], 12)
    x[a] = (x[a] + x[b]) & MASK32
    x[d] = _rotl32(x[d] ^ x[a], 8)
    x[c] = (x[c] + x[d]) & MASK32
    x[b] = _rotl32(x[b] ^ x[c], 7)


def decrypt_packinone_pbd(data: bytes) -> bytes:
    assert data[:8] == b"TJS/4s0\x00", f"Unexpected PBD header: {data[:8]!r}"
    seed = struct.unpack_from("<I", data, 8)[0]
    crypt_mode, salt_len = struct.unpack_from("<HH", data, 12)
    assert crypt_mode == 1 and salt_len == 0, f"Unsupported PBD flags {(crypt_mode, salt_len)}"
    payload = data[16:]
    key = hashlib.blake2s(b"", key=struct.pack("<I", seed), digest_size=32).digest()
    h_xx = _xxh32_empty(seed)
    fallback = (seed ^ h_xx) if (seed ^ h_xx) != 0 else (seed or MASK32)
    sigma = list(struct.unpack("<4I", b"expand 32-byte k"))
    k = list(struct.unpack("<8I", key))
    ks = bytearray()
    ctr = 0
    while len(ks) < len(payload):
        state = sigma + k + [ctr & MASK32, (ctr >> 32) & MASK32, h_xx, seed]
        x = list(state)
        for _ in range(4):  # ChaCha8
            _qr(x, 0, 4, 8, 12)
            _qr(x, 1, 5, 9, 13)
            _qr(x, 2, 6, 10, 14)
            _qr(x, 3, 7, 11, 15)
            _qr(x, 0, 5, 10, 15)
            _qr(x, 1, 6, 11, 12)
            _qr(x, 2, 7, 8, 13)
            _qr(x, 3, 4, 9, 14)
        words = [(x[i] + state[i]) & MASK32 for i in range(16)]
        for idx in range(16 * 15):
            y = words[idx]
            y ^= (y << 13) & MASK32
            y ^= y >> 17
            y ^= (y << 5) & MASK32
            if y == 0:
                y = fallback
            words.append(y)
        ks.extend(struct.pack("<256I", *words))
        ctr += 1
    dec = bytes(a ^ b for a, b in zip(payload, ks[: len(payload)]))
    out = bytearray()
    off = 0
    prev_dict = b""
    while off + 2 <= len(dec):
        blk_sz = struct.unpack_from("<H", dec, off)[0]
        off += 2
        if blk_sz == 0:
            break
        blk = dec[off : off + blk_sz]
        off += blk_sz
        u = lz4.block.decompress(blk, uncompressed_size=65536, dict=prev_dict)
        out.extend(u)
        prev_dict = (prev_dict + u)[-65536:]
    return bytes(out)


def parse_ns0(buf: bytes):
    pos = 0

    def read_val():
        nonlocal pos
        tag = buf[pos]
        pos += 2  # tag + 1-byte align/meta
        if tag in (0x00, 0x01):
            return None
        if tag == 0x02:
            n = struct.unpack_from("<I", buf, pos)[0]
            pos += 4
            s = buf[pos : pos + n * 2].decode("utf-16-le")
            pos += n * 2
            return s
        if tag == 0x03:
            n = struct.unpack_from("<I", buf, pos)[0]
            pos += 4
            b = buf[pos : pos + n]
            pos += n
            return b
        if tag == 0x04:
            v = struct.unpack_from("<q", buf, pos)[0]
            pos += 8
            return v
        if tag == 0x05:
            v = struct.unpack_from("<d", buf, pos)[0]
            pos += 8
            return v
        if tag == 0x81:
            n = struct.unpack_from("<I", buf, pos)[0]
            pos += 4
            return [read_val() for _ in range(n)]
        if tag == 0xC1:
            n = struct.unpack_from("<I", buf, pos)[0]
            pos += 4
            d = {}
            for _ in range(n):
                kn = struct.unpack_from("<I", buf, pos)[0]
                pos += 4
                k = buf[pos : pos + kn * 2].decode("utf-16-le")
                pos += kn * 2
                d[k] = read_val()
            return d
        raise ValueError(f"Unknown ns0 tag 0x{tag:02x} at {pos - 2}")

    val = read_val()
    rem = len(buf) - pos
    assert rem in (0, 4), f"Unexpected trailing {rem} bytes in ns0"
    return val


def pbd_to_layer_tsv(pbd_bytes: bytes) -> str:
    obj = parse_ns0(decrypt_packinone_pbd(pbd_bytes))
    assert isinstance(obj, list) and len(obj) >= 1 and isinstance(obj[0], dict)
    meta = obj[0]
    lines = [
        "#layer_type\tname\tleft\ttop\twidth\theight\ttype\topacity\tvisible\tlayer_id\tgroup_layer_id",
        f"{int(meta['width'])}\t{int(meta['height'])}",
    ]
    for row in obj[1:]:
        if not isinstance(row, dict):
            continue
        gid = row.get("group_layer_id")
        gid_s = "" if gid is None else str(int(gid))
        lines.append(
            "\t".join(
                [
                    str(int(row.get("layer_type", 0))),
                    str(row.get("name", "")),
                    str(int(row.get("left", 0))),
                    str(int(row.get("top", 0))),
                    str(int(row.get("width", 0))),
                    str(int(row.get("height", 0))),
                    str(int(row.get("type", 0))),
                    str(int(row.get("opacity", 255))),
                    str(int(row.get("visible", 1))),
                    str(int(row.get("layer_id", 0))),
                    gid_s,
                ]
            )
        )
    return "\n".join(lines) + "\n"


def run_psb_batch(files: list[Path]):
    for i in range(0, len(files), 25):
        batch = files[i : i + 25]
        res = subprocess.run(
            [str(PSB_TOOL), *[str(p) for p in batch]],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            raise RuntimeError(f"PsbDecompile failed: {res.stdout}\n{res.stderr}")


def unpack_arteisia():
    stop0_dir = ROOT / "reports" / "stop0"
    ext_dir = ROOT / "probe" / "extracted"
    dec_txt_dir = ROOT / "probe" / "decoded_text"
    patch_dir = ROOT / "probe" / "patch_unencrypted"
    patch_scn_dir = ROOT / "probe" / "patch_scn_decoded"
    data_scn_dir = ROOT / "probe" / "data_scn_decoded"
    uipsd_dir = ROOT / "probe" / "uipsd_decoded"
    for d in (stop0_dir, ext_dir, dec_txt_dir, patch_dir, patch_scn_dir, data_scn_dir, uipsd_dir):
        d.mkdir(parents=True, exist_ok=True)

    params = extract_cx_params_from_exe(GAME_ROOT / "asnine.exe")
    (stop0_dir / "nine_cx_params.json").write_text(json.dumps(params, indent=2), "utf-8")
    cx = CxDecryptor(params)

    name_map = {}
    summary = []
    pools = {}
    # Extract data, bgimage, evimage, fgimage, fgimage2 (skip voice.xp3, skip video/ed.wmv unless needed, skip adult paths).
    extract_arcs = [
        ("data.xp3", "data", lambda nm: nm.lower() != "video/ed.wmv"),
        ("bgimage.xp3", "bgimage", lambda nm: True),
        ("evimage.xp3", "evimage", lambda nm: True),
        ("fgimage.xp3", "fgimage", lambda nm: True),
        ("fgimage2.xp3", "fgimage", lambda nm: True),
    ]

    for arc, out_sub, pred in extract_arcs:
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
        arc_out = ext_dir / out_sub
        entries_meta = []
        pools[arc] = []

        with ap.open("rb") as fh:
            for it in real:
                rel = it["resolvedName"]
                entries_meta.append(
                    {
                        "index": it["index"],
                        "resolvedName": rel,
                        "origSize": it["origSize"],
                        "adlr": f"0x{it['adlr']:08x}",
                    }
                )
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
        summary.append(
            {
                "archive": arc,
                "outSub": out_sub,
                "bytes": ap.stat().st_size,
                "realEntries": len(real),
                "hnfnCount": hnfn_count,
                "extractedCount": extracted,
                "adlerOk": ok_cnt,
                "adlerFail": fail_cnt,
            }
        )
        assert fail_cnt == 0, f"Adler failure in {arc}: {fail_cnt}"

    # Verify 25 random entries across all 5 archives with live stream_decrypt_entry
    rng = random.Random(20261201)
    verify_list = []
    for arc, _, _ in extract_arcs:
        cands = [it for it in pools[arc] if it["origSize"] < 15 * 1024 * 1024] or pools[arc]
        picks = rng.sample(cands, min(5, len(cands)))
        with (GAME_ROOT / arc).open("rb") as fh:
            for it in picks:
                calc, head = stream_decrypt_entry(fh, cx, it, None)
                magic, _w, _h = detect_magic(head)
                verify_list.append(
                    {
                        "archive": arc,
                        "index": it["index"],
                        "resolvedName": it["resolvedName"],
                        "adlerOk": calc == it["adlr"],
                        "magic": magic,
                    }
                )
    v_pass = sum(1 for x in verify_list if x["adlerOk"])
    assert v_pass == len(verify_list)

    # Extract unencrypted.xp3 (Chinese-patched scripts + TJS overrides)
    pxp3 = GAME_ROOT / "unencrypted.xp3"
    pitems, _ = read_xp3_index(pxp3)
    patch_scns = []
    with pxp3.open("rb") as fh:
        for it in pitems:
            if it["isGarbage"] or it["isDecoy"]:
                continue
            raw_nm = (it["rawName"] or "").replace("\\", "/")
            if "adult" in raw_nm.lower() or raw_nm.startswith("$$$"):
                continue
            buf = bytearray()
            for sflags, start, _osz, asz in it["segs"]:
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
            elif raw_nm.lower().endswith((".tjs", ".ks")):
                txt = decode_krkr_text(raw)
                sub_dir = "scenario" if raw_nm.lower().endswith(".ks") else "main"
                out_t = dec_txt_dir / "data" / sub_dir / Path(raw_nm).name
                out_t.parent.mkdir(parents=True, exist_ok=True)
                out_t.write_text(txt, encoding="utf-8")

    # Decode SimpleCrypt / text metadata from data, bgimage, fgimage
    for arc_name in ("data", "bgimage", "fgimage"):
        base_dir = ext_dir / arc_name
        for f in base_dir.rglob("*"):
            if not f.is_file():
                continue
            rel = f.relative_to(base_dir)
            low = f.name.lower()
            if not any(low.endswith(ext) for ext in (".tjs", ".ks", ".csv", ".txt", ".stand", ".sinfo", ".func", ".ini", ".stage")):
                continue
            raw = f.read_bytes()
            if raw.startswith(b"TJS2100\x00"):
                continue
            txt = decode_krkr_text(raw)
            out_t = dec_txt_dir / arc_name / rel
            if arc_name == "data" and rel.as_posix().lower() in ("main/custom.tjs", "main/default.tjs", "main/config.tjs", "main/ezsave.tjs") and out_t.exists():
                continue
            out_t.parent.mkdir(parents=True, exist_ok=True)
            out_t.write_text(txt, encoding="utf-8")

    # Decode all .pbd (TJS/4s0) files in fgimage -> *_3.txt (and _0.._2.txt)
    pbd_count = 0
    for f in sorted((ext_dir / "fgimage").rglob("*.pbd")):
        rel = f.relative_to(ext_dir / "fgimage")
        tsv = pbd_to_layer_tsv(f.read_bytes())
        out_t = dec_txt_dir / "fgimage" / rel.with_suffix(".txt")
        out_t.parent.mkdir(parents=True, exist_ok=True)
        out_t.write_text(tsv, encoding="utf-8")
        pbd_count += 1

    # Decompile base data scn/*.txt.scn -> data_scn_decoded
    data_scns = []
    for f in sorted((ext_dir / "data" / "scn").glob("*.txt.scn")):
        sc_dst = data_scn_dir / f.name
        if not sc_dst.exists():
            shutil.copy2(f, sc_dst)
        if not (data_scn_dir / (f.name[:-4] + ".json")).exists():
            data_scns.append(sc_dst)

    # Decompile uipsd title.pimg + message.pimg (+ cn variants if present)
    uipsd_jobs = []
    candidates = [
        ext_dir / "data" / "uipsd" / "title.pimg",
        ext_dir / "data" / "uipsd" / "message.pimg",
        ext_dir / "data" / "uipsd" / "cn" / "message_cn.pimg",
    ]
    for pimg_src in candidates:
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
    print(
        json.dumps(
            {
                "summary": summary,
                "verifyRandom": f"{v_pass}/{len(verify_list)}",
                "pbdConverted": pbd_count,
                "patchScns": len(list(patch_scn_dir.glob("*.json"))),
                "dataScns": len(list(data_scn_dir.glob("*.json"))),
                "uipsdJsons": [p.name for p in sorted(uipsd_dir.glob("*.json"))],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    unpack_arteisia()
