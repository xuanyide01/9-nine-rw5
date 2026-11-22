"""Read-only probe of 9-nine- (nine_kokoiro) Steam XP3 archives, TPM control block, and Chinese patch unencrypted.xp3."""
import collections
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GAME_ROOT = Path(r"G:\SteamLibrary\steamapps\common\nine_kokoiro")
PATCH_ROOT = Path(r"I:\galgame\补丁\9-nine-九次九日九重色")
WORK_ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
STOP0_DIR = WORK_ROOT / "reports" / "stop0"
PROBE_DIR = WORK_ROOT / "probe"
STOP0_DIR.mkdir(parents=True, exist_ok=True)
PROBE_DIR.mkdir(parents=True, exist_ok=True)

MAGIC = b"XP3\r\n \n\x1a\x8bg\x01"
CTL_SIG = b" Encryption control block"
BASE_ARCHIVES = [
    "data.xp3",
    "evimage.xp3",
    "fgimage.xp3",
    "video.xp3",
    "voice.xp3",
    "steam.xp3",
]


def md5_utf16le(name: str) -> str:
    return hashlib.md5(name.lower().encode("utf-16le")).hexdigest()


def iter_chunks(data: bytes):
    pos = 0
    n = len(data)
    while pos + 12 <= n:
        tag = data[pos : pos + 4].decode("latin1")
        size = struct.unpack_from("<Q", data, pos + 4)[0]
        if size > n - pos - 12:
            yield ("__TRUNCATED__", data[pos:])
            break
        yield (tag, data[pos + 12 : pos + 12 + size])
        pos += 12 + size


def parse_file_chunk(ch: bytes):
    entry = {"subtags": []}
    for tag, sub in iter_chunks(ch):
        entry["subtags"].append(tag)
        if tag == "info":
            flags, orig_size, arc_size, name_len = struct.unpack_from("<IQQH", sub, 0)
            name = sub[22 : 22 + name_len * 2].decode("utf-16le", errors="replace")
            entry["info"] = {
                "flags": flags,
                "origSize": orig_size,
                "arcSize": arc_size,
                "name": name,
            }
        elif tag == "segm":
            segs = []
            for off in range(0, len(sub), 28):
                if off + 28 <= len(sub):
                    sflags, start, osz, asz = struct.unpack_from("<IQQQ", sub, off)
                    segs.append({
                        "flags": sflags,
                        "offset": start,
                        "origSize": osz,
                        "arcSize": asz,
                    })
            entry["segm"] = segs
        elif tag == "adlr":
            entry["adlr"] = struct.unpack_from("<I", sub, 0)[0]
        elif tag == "time":
            entry["time"] = struct.unpack_from("<Q", sub, 0)[0]
        else:
            entry[f"extra_{tag}"] = sub[:64].hex()
    return entry


def inspect_xp3(xp3_path: Path):
    fsize = xp3_path.stat().st_size
    info = {"archive": xp3_path.name, "fileSize": fsize}
    with xp3_path.open("rb") as f:
        head = f.read(64)
        info["headerHex"] = head.hex()
        f.seek(max(0, fsize - 128))
        tail = f.read(128)
        info["tailHex"] = tail.hex()
        info["hasHxv4InTail"] = b"Hxv4" in tail

        if head[:11] != MAGIC:
            info["error"] = "Not standard XP3 magic"
            return info, []

        idx_offset = struct.unpack_from("<Q", head, 11)[0]
        info["initialOffset"] = idx_offset
        cur_off = idx_offset

        parts = []
        part_meta = []
        end_of_last = 0
        for _ in range(32):
            f.seek(cur_off)
            fb = f.read(1)
            if not fb:
                break
            flag = fb[0]
            packed = struct.unpack("<Q", f.read(8))[0]
            raw_len = struct.unpack("<Q", f.read(8))[0] if (flag & 1) else packed
            blob = f.read(packed)
            end_pos = f.tell()
            if end_pos > end_of_last:
                end_of_last = end_pos
            if flag & 1:
                blob = zlib.decompress(blob)
            if raw_len > 0:
                parts.append(blob)
            part_meta.append({
                "offset": cur_off,
                "flag": flag,
                "packed": packed,
                "raw": raw_len,
                "endPos": end_pos,
            })
            if not (flag & 0x80):
                break
            cur_off = struct.unpack("<Q", f.read(8))[0]

        info["indexParts"] = part_meta
        info["bytesAfterLastIndex"] = fsize - end_of_last
        raw_index = b"".join(parts)
        info["rawIndexBytes"] = len(raw_index)

        top_tags = collections.Counter()
        sub_tags = collections.Counter()
        non_file_chunks = []
        entries = []
        for tag, ch in iter_chunks(raw_index):
            top_tags[tag] += 1
            if tag != "File":
                non_file_chunks.append({
                    "tag": tag,
                    "size": len(ch),
                    "headHex": ch[:64].hex(),
                })
                continue
            ent = parse_file_chunk(ch)
            for st in ent["subtags"]:
                sub_tags[st] += 1
            ent["index"] = len(entries)
            entries.append(ent)

        info["topTags"] = dict(top_tags)
        info["subTags"] = dict(sub_tags)
        info["nonFileChunks"] = non_file_chunks
        info["entryCount"] = len(entries)
        info["sampleNames"] = [e["info"]["name"] for e in entries[:10] if "info" in e]
        info["sampleFlags"] = dict(collections.Counter(e["info"]["flags"] for e in entries if "info" in e))
        # Check if names look like 32-char lowercase hex MD5
        hex32 = sum(
            1
            for e in entries
            if "info" in e
            and len(e["info"]["name"]) == 32
            and all(c in "0123456789abcdef" for c in e["info"]["name"])
        )
        info["hex32NameCount"] = hex32
        return info, entries


def extract_raw_entry(xp3_path: Path, entry: dict) -> bytes:
    out = bytearray()
    with xp3_path.open("rb") as f:
        for seg in entry.get("segm", []):
            f.seek(seg["offset"])
            blob = f.read(seg["arcSize"])
            if seg["flags"] & 7:
                blob = zlib.decompress(blob)
            out.extend(blob)
    return bytes(out)


def main():
    # 1. List game directory (read-only)
    game_files = []
    if GAME_ROOT.exists():
        for p in sorted(GAME_ROOT.rglob("*")):
            if p.is_file():
                rel = str(p.relative_to(GAME_ROOT))
                game_files.append({"path": rel, "size": p.stat().st_size})
    (STOP0_DIR / "game_dir_listing.json").write_text(
        json.dumps(game_files, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Game dir files: {len(game_files)}")

    # 2. Scan DLL/TPM/EXE files in game root for CxEncryption control block signature (read-only!)
    ctl_hits = []
    for item in game_files:
        rel = item["path"]
        low = rel.lower()
        if any(low.endswith(ext) for ext in (".tpm", ".dll", ".exe")):
            p = GAME_ROOT / rel
            data = p.read_bytes()
            inv_sig = bytes((~b) & 0xFF for b in CTL_SIG)
            for label, sig in (("plain", CTL_SIG), ("inverted", inv_sig)):
                pos = data.find(sig)
                if pos != -1:
                    blk = data[pos : pos + 4096]
                    out_blk = PROBE_DIR / f"ctlblock_{Path(rel).name}_{label}.bin"
                    out_blk.write_bytes(blk)
                    ctl_hits.append({
                        "file": rel,
                        "kind": label,
                        "offset": pos,
                        "size": len(blk),
                        "savedTo": str(out_blk),
                        "sha256": hashlib.sha256(blk).hexdigest(),
                    })
                    print(f"FOUND {label} control block in {rel} at 0x{pos:x} ({len(blk)} B)")
    (STOP0_DIR / "control_block_scan.json").write_text(
        json.dumps(ctl_hits, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 3. Inspect base XP3 archives
    summary = []
    for arc in BASE_ARCHIVES:
        p = GAME_ROOT / arc
        if not p.exists():
            print(f"MISSING {arc}")
            continue
        info, entries = inspect_xp3(p)
        summary.append(info)
        (STOP0_DIR / f"{arc}.raw_entries.json").write_text(
            json.dumps(entries, ensure_ascii=False), encoding="utf-8"
        )
        print(
            f"{arc}: {info['fileSize']} B, entries={info.get('entryCount')}, "
            f"hex32={info.get('hex32NameCount')}, topTags={info.get('topTags')}, "
            f"subTags={info.get('subTags')}, sample={info.get('sampleNames', [])[:3]}"
        )
        # Extract sample encrypted entries for offline cryptanalysis
        if arc == "evimage.xp3":
            target_md5 = md5_utf16le("ev103a.png")
            for e in entries:
                if e.get("info", {}).get("name") == target_md5:
                    raw_ev = extract_raw_entry(p, e)
                    (PROBE_DIR / "sample_ev103a.enc").write_bytes(raw_ev)
                    (PROBE_DIR / "sample_ev103a.meta.json").write_text(
                        json.dumps(e, indent=2), encoding="utf-8"
                    )
                    print(f"  Saved sample ev103a.png raw ({len(raw_ev)} B), adlr=0x{e['adlr']:08x}, head={raw_ev[:16].hex()}")
                    break
        if arc == "data.xp3":
            # Also save startup.tjs or first 3 small entries if present
            for cand in ("startup.tjs", "config.tjs", "custom.tjs"):
                h = md5_utf16le(cand)
                for e in entries:
                    nm = e.get("info", {}).get("name", "")
                    if nm == cand or nm == h:
                        raw_d = extract_raw_entry(p, e)
                        (PROBE_DIR / f"sample_data_{cand}.enc").write_bytes(raw_d)
                        (PROBE_DIR / f"sample_data_{cand}.meta.json").write_text(
                            json.dumps(e, indent=2), encoding="utf-8"
                        )
                        print(f"  Saved sample data {cand} ({len(raw_d)} B), adlr=0x{e['adlr']:08x}, head={raw_d[:16].hex()}")
                        break
        if arc == "steam.xp3":
            for i, e in enumerate(entries[:5]):
                raw_s = extract_raw_entry(p, e)
                (PROBE_DIR / f"sample_steam_{i}.enc").write_bytes(raw_s)
                (PROBE_DIR / f"sample_steam_{i}.meta.json").write_text(
                    json.dumps(e, indent=2), encoding="utf-8"
                )

    (STOP0_DIR / "raw_xp3_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # 4. Inspect & extract ONLY unencrypted.xp3 from PATCH_ROOT (strictly ignore adult.xp3*)
    patch_xp3 = PATCH_ROOT / "unencrypted.xp3"
    if patch_xp3.exists():
        pinfo, pentries = inspect_xp3(patch_xp3)
        (STOP0_DIR / "patch_unencrypted.raw_entries.json").write_text(
            json.dumps({"info": pinfo, "entries": pentries}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        out_patch = PROBE_DIR / "patch_unencrypted"
        out_patch.mkdir(parents=True, exist_ok=True)
        for e in pentries:
            nm = e["info"]["name"]
            if "adult" in nm.lower():
                continue
            raw = extract_raw_entry(patch_xp3, e)
            adlr = zlib.adler32(raw) & 0xFFFFFFFF
            dest = out_patch / nm.replace("\\", "/")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
            print(f"  patch unencrypted: {nm} ({len(raw)} B, adlr_ok={adlr == e.get('adlr')}, head={raw[:8].hex()})")


if __name__ == "__main__":
    main()
