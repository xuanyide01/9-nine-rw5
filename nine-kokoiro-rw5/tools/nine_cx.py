"""Standalone pure-Python KiriKiri CxEncryption decryptor & XP3 extractor for 9-nine- (nine_kokoiro).

Zero external dependencies (stdlib only). Uses bytes.translate for C-speed bulk XOR (>1 GB/s).

Usage:
  python nine_cx.py selftest
  python nine_cx.py probe
  python nine_cx.py extract <archive.xp3> <outDir> <ALL|idx1,idx2|name1,name2|@listfile>
"""
import collections
import hashlib
import json
import random
import struct
import sys
import zlib
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

WORK_ROOT = Path(r"E:\Antigravity\nine-kokoiro-rw5")
GAME_ROOT = Path(r"G:\SteamLibrary\steamapps\common\nine_kokoiro")
PARAMS_PATH = WORK_ROOT / "reports" / "stop0" / "nine_cx_params.json"
STOP0_DIR = WORK_ROOT / "reports" / "stop0"
PROBE_EXTRACT_DIR = WORK_ROOT / "probe" / "extracted"

XP3_MAGIC = b"XP3\r\n \n\x1a\x8bg\x01"
BASE_ARCHIVES = ["data.xp3", "evimage.xp3", "fgimage.xp3", "video.xp3", "voice.xp3", "steam.xp3"]

# Precomputed 256 byte-translation tables for C-speed single-byte XOR
XOR_TABLES = [bytes(i ^ k for i in range(256)) for k in range(256)]

MASK32 = 0xFFFFFFFF

# CxByteCode opcodes
NOP = 0
RETN = 1
MOV_EDI_ARG = 2
PUSH_EBX = 3
POP_EBX = 4
PUSH_ECX = 5
POP_ECX = 6
MOV_EAX_EBX = 7
MOV_EBX_EAX = 8
MOV_ECX_EBX = 9
MOV_EAX_CONTROL_BLOCK = 10
MOV_EAX_EDI = 11
MOV_EAX_INDIRECT = 12
ADD_EAX_EBX = 13
SUB_EAX_EBX = 14
IMUL_EAX_EBX = 15
AND_ECX_0F = 16
SHR_EBX_1 = 17
SHL_EAX_1 = 18
SHR_EAX_CL = 19
SHL_EAX_CL = 20
OR_EAX_EBX = 21
NOT_EAX = 22
NEG_EAX = 23
DEC_EAX = 24
INC_EAX = 25

IMMED = 0x100
MOV_EAX_IMMED = 0x101
AND_EBX_IMMED = 0x102
AND_EAX_IMMED = 0x103
XOR_EAX_IMMED = 0x104
ADD_EAX_IMMED = 0x105
SUB_EAX_IMMED = 0x106


class CxProgram:
    LENGTH_LIMIT = 0x80

    def __init__(self, seed: int, control_block: list[int]):
        self.seed = seed & MASK32
        self.control_block = control_block
        self.code: list[int] = []
        self.length = 0

    def clear(self):
        self.code.clear()
        self.length = 0

    def emit_nop(self, count: int) -> bool:
        if self.length + count > self.LENGTH_LIMIT:
            return False
        self.length += count
        return True

    def emit(self, op: int, length: int = 1) -> bool:
        if self.length + length > self.LENGTH_LIMIT:
            return False
        self.length += length
        self.code.append(op)
        return True

    def emit_u32(self, x: int) -> bool:
        if self.length + 4 > self.LENGTH_LIMIT:
            return False
        self.length += 4
        self.code.append(x & MASK32)
        return True

    def get_random(self) -> int:
        seed = self.seed
        self.seed = (1103515245 * seed + 12345) & MASK32
        return (self.seed ^ ((seed << 16) & MASK32) ^ (seed >> 16)) & MASK32

    def emit_random(self) -> bool:
        return self.emit_u32(self.get_random())

    def execute(self, h: int) -> int:
        eax = ebx = ecx = edi = 0
        stack: list[int] = []
        code = self.code
        cb = self.control_block
        i = 0
        n = len(code)
        while i < n:
            bc = code[i]
            i += 1
            immed = 0
            if bc & IMMED:
                immed = code[i]
                i += 1
            if bc == MOV_EDI_ARG:
                edi = h & MASK32
            elif bc == PUSH_EBX:
                stack.append(ebx)
            elif bc == POP_EBX:
                ebx = stack.pop()
            elif bc == PUSH_ECX:
                stack.append(ecx)
            elif bc == POP_ECX:
                ecx = stack.pop()
            elif bc == MOV_EBX_EAX:
                ebx = eax
            elif bc == MOV_EAX_EDI:
                eax = edi
            elif bc == MOV_ECX_EBX:
                ecx = ebx
            elif bc == MOV_EAX_EBX:
                eax = ebx
            elif bc == AND_ECX_0F:
                ecx &= 0x0F
            elif bc == SHR_EBX_1:
                ebx >>= 1
            elif bc == SHL_EAX_1:
                eax = (eax << 1) & MASK32
            elif bc == SHR_EAX_CL:
                eax >>= (ecx & 31)
            elif bc == SHL_EAX_CL:
                eax = (eax << (ecx & 31)) & MASK32
            elif bc == OR_EAX_EBX:
                eax |= ebx
            elif bc == NOT_EAX:
                eax = (~eax) & MASK32
            elif bc == NEG_EAX:
                eax = (-eax) & MASK32
            elif bc == DEC_EAX:
                eax = (eax - 1) & MASK32
            elif bc == INC_EAX:
                eax = (eax + 1) & MASK32
            elif bc == ADD_EAX_EBX:
                eax = (eax + ebx) & MASK32
            elif bc == SUB_EAX_EBX:
                eax = (eax - ebx) & MASK32
            elif bc == IMUL_EAX_EBX:
                eax = (eax * ebx) & MASK32
            elif bc == ADD_EAX_IMMED:
                eax = (eax + immed) & MASK32
            elif bc == SUB_EAX_IMMED:
                eax = (eax - immed) & MASK32
            elif bc == AND_EBX_IMMED:
                ebx &= immed
            elif bc == AND_EAX_IMMED:
                eax &= immed
            elif bc == XOR_EAX_IMMED:
                eax ^= immed
            elif bc == MOV_EAX_IMMED:
                eax = immed
            elif bc == MOV_EAX_INDIRECT:
                eax = (~cb[eax]) & MASK32
            elif bc == RETN:
                return eax
            elif bc in (NOP, IMMED):
                pass
            else:
                raise RuntimeError(f"Unknown Cx bytecode {bc}")
        raise RuntimeError("Cx program ended without RETN")


class CxDecryptor:
    def __init__(self, params: dict):
        self.mask = int(params["mask"])
        self.offset = int(params["offset"])
        self.prolog_order = list(params["prologOrder"])
        self.odd_order = list(params["oddBranchOrder"])
        self.even_order = list(params["evenBranchOrder"])
        self.control_block = [int(x) & MASK32 for x in params["controlBlock"]]
        self._programs: list[CxProgram | None] = [None] * 0x80

    @classmethod
    def from_file(cls, path: Path = PARAMS_PATH) -> "CxDecryptor":
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def _generate_program(self, seed: int) -> CxProgram:
        prog = CxProgram(seed, self.control_block)
        for stage in range(5, 0, -1):
            if self._emit_code(prog, stage):
                return prog
            prog.clear()
        raise RuntimeError(f"Cx program overflow for seed {seed}")

    def _emit_code(self, p: CxProgram, stage: int) -> bool:
        return (
            p.emit_nop(5)
            and p.emit(MOV_EDI_ARG, 4)
            and self._emit_body(p, stage)
            and p.emit_nop(5)
            and p.emit(RETN)
        )

    def _emit_body(self, p: CxProgram, stage: int) -> bool:
        if stage == 1:
            return self._emit_prolog(p)
        if not p.emit(PUSH_EBX):
            return False
        if p.get_random() & 1:
            if not self._emit_body(p, stage - 1):
                return False
        else:
            if not self._emit_body2(p, stage - 1):
                return False
        if not p.emit(MOV_EBX_EAX, 2):
            return False
        if p.get_random() & 1:
            if not self._emit_body(p, stage - 1):
                return False
        else:
            if not self._emit_body2(p, stage - 1):
                return False
        return self._emit_odd_branch(p) and p.emit(POP_EBX)

    def _emit_body2(self, p: CxProgram, stage: int) -> bool:
        if stage == 1:
            return self._emit_prolog(p)
        rc = self._emit_body(p, stage - 1) if (p.get_random() & 1) else self._emit_body2(p, stage - 1)
        return rc and self._emit_even_branch(p)

    def _emit_prolog(self, p: CxProgram) -> bool:
        k = self.prolog_order[p.get_random() % 3]
        if k == 2:
            return (
                p.emit_nop(5)
                and p.emit(MOV_EAX_IMMED, 2)
                and p.emit_u32(p.get_random() & 0x3FF)
                and p.emit(MOV_EAX_INDIRECT, 0)
            )
        if k == 1:
            return p.emit(MOV_EAX_EDI, 2)
        if k == 0:
            return p.emit(MOV_EAX_IMMED) and p.emit_random()
        return True

    def _emit_even_branch(self, p: CxProgram) -> bool:
        k = self.even_order[p.get_random() & 7]
        if k == 0:
            return p.emit(NOT_EAX, 2)
        if k == 1:
            return p.emit(DEC_EAX)
        if k == 2:
            return p.emit(NEG_EAX, 2)
        if k == 3:
            return p.emit(INC_EAX)
        if k == 4:
            return (
                p.emit_nop(5)
                and p.emit(AND_EAX_IMMED)
                and p.emit_u32(0x3FF)
                and p.emit(MOV_EAX_INDIRECT, 3)
            )
        if k == 5:
            return (
                p.emit(PUSH_EBX)
                and p.emit(MOV_EBX_EAX, 2)
                and p.emit(AND_EBX_IMMED, 2)
                and p.emit_u32(0xAAAAAAAA)
                and p.emit(AND_EAX_IMMED)
                and p.emit_u32(0x55555555)
                and p.emit(SHR_EBX_1, 2)
                and p.emit(SHL_EAX_1, 2)
                and p.emit(OR_EAX_EBX, 2)
                and p.emit(POP_EBX)
            )
        if k == 6:
            return p.emit(XOR_EAX_IMMED) and p.emit_random()
        if k == 7:
            op = ADD_EAX_IMMED if (p.get_random() & 1) else SUB_EAX_IMMED
            return p.emit(op) and p.emit_random()
        return True

    def _emit_odd_branch(self, p: CxProgram) -> bool:
        k = self.odd_order[p.get_random() % 6]
        if k == 0:
            return (
                p.emit(PUSH_ECX)
                and p.emit(MOV_ECX_EBX, 2)
                and p.emit(AND_ECX_0F, 3)
                and p.emit(SHR_EAX_CL, 2)
                and p.emit(POP_ECX)
            )
        if k == 1:
            return (
                p.emit(PUSH_ECX)
                and p.emit(MOV_ECX_EBX, 2)
                and p.emit(AND_ECX_0F, 3)
                and p.emit(SHL_EAX_CL, 2)
                and p.emit(POP_ECX)
            )
        if k == 2:
            return p.emit(ADD_EAX_EBX, 2)
        if k == 3:
            return p.emit(NEG_EAX, 2) and p.emit(ADD_EAX_EBX, 2)
        if k == 4:
            return p.emit(IMUL_EAX_EBX, 3)
        if k == 5:
            return p.emit(SUB_EAX_EBX, 2)
        return True

    def _execute_xcode(self, h: int) -> tuple[int, int]:
        seed = h & 0x7F
        prog = self._programs[seed]
        if prog is None:
            prog = self._generate_program(seed)
            self._programs[seed] = prog
        hh = (h >> 7) & MASK32
        r1 = prog.execute(hh)
        r2 = prog.execute((~hh) & MASK32)
        return r1, r2

    def _span_params(self, key: int) -> tuple[int, int, int, int, int]:
        r1, r2 = self._execute_xcode(key)
        k1 = (r2 >> 16) & 0xFFFF
        k2 = r2 & 0xFFFF
        k3 = r1 & 0xFF
        if k1 == k2:
            k2 += 1
        if k3 == 0:
            k3 = 1
        return k1, (r1 >> 8) & 0xFF, k2, (r1 >> 16) & 0xFF, k3

    def _decode_chunk(self, key: int, offset: int, data: bytes) -> bytes:
        k1, v1, k2, v2, k3 = self._span_params(key)
        end = offset + len(data)
        need_patch = (offset <= k1 < end) or (offset <= k2 < end)
        out = data.translate(XOR_TABLES[k3])
        if not need_patch:
            return out
        ba = bytearray(out)
        if offset <= k2 < end:
            ba[k2 - offset] ^= v2
        if offset <= k1 < end:
            ba[k1 - offset] ^= v1
        return bytes(ba)

    def decrypt_chunk(self, adlr: int, offset: int, data: bytes) -> bytes:
        base_offset = (adlr & self.mask) + self.offset
        n = len(data)
        if offset + n <= base_offset:
            return self._decode_chunk(adlr, offset, data)
        key2 = ((adlr >> 16) ^ adlr) & MASK32
        if offset >= base_offset:
            return self._decode_chunk(key2, offset, data)
        split = base_offset - offset
        return self._decode_chunk(adlr, offset, data[:split]) + self._decode_chunk(key2, base_offset, data[split:])


def md5_utf16le(name: str) -> str:
    # KiriKiri lowercases ASCII A-Z only (leaves full-width Ａ-Ｚ unchanged) before UTF-16LE MD5
    norm = "".join(chr(ord(c) + 32) if "A" <= c <= "Z" else c for c in name)
    return hashlib.md5(norm.encode("utf-16le")).hexdigest()


def iter_chunks(data: bytes):
    pos = 0
    n = len(data)
    while pos + 12 <= n:
        tag = data[pos : pos + 4].decode("latin1")
        size = struct.unpack_from("<Q", data, pos + 4)[0]
        yield tag, data[pos + 12 : pos + 12 + size]
        pos += 12 + size


def read_xp3_index(xp3_path: Path) -> tuple[list[dict], int]:
    hnfn_by_md5: dict[str, str] = {}
    hnfn_by_adlr: dict[int, list[str]] = collections.defaultdict(list)
    hnfn_count = 0
    items: list[dict] = []

    with xp3_path.open("rb") as f:
        head = f.read(19)
        if head[:11] != XP3_MAGIC:
            raise ValueError(f"Not XP3: {xp3_path}")
        cur_off = struct.unpack_from("<Q", head, 11)[0]
        parts = []
        for _ in range(32):
            f.seek(cur_off)
            fb = f.read(1)
            if not fb:
                break
            flag = fb[0]
            packed = struct.unpack("<Q", f.read(8))[0]
            raw_len = struct.unpack("<Q", f.read(8))[0] if (flag & 1) else packed
            blob = f.read(packed)
            if flag & 1:
                blob = zlib.decompress(blob)
            if raw_len > 0:
                parts.append(blob)
            if not (flag & 0x80):
                break
            cur_off = struct.unpack("<Q", f.read(8))[0]

    raw_index = b"".join(parts)
    for tag, ch in iter_chunks(raw_index):
        if tag == "hnfn":
            hnfn_count += 1
            adlr, nlen = struct.unpack_from("<IH", ch, 0)
            nm = ch[6 : 6 + nlen * 2].decode("utf-16le", errors="replace")
            h = md5_utf16le(nm)
            hnfn_by_md5.setdefault(h, nm)
            hnfn_by_adlr[adlr].append(nm)
        elif tag == "File":
            it = {"index": len(items), "segs": []}
            for stag, sub in iter_chunks(ch):
                if stag == "info":
                    flags, osz, asz, nlen = struct.unpack_from("<IQQH", sub, 0)
                    it["flags"] = flags
                    it["origSize"] = osz
                    it["arcSize"] = asz
                    it["rawName"] = sub[22 : 22 + nlen * 2].decode("utf-16le", errors="replace")
                elif stag == "segm":
                    for off in range(0, len(sub), 28):
                        if off + 28 <= len(sub):
                            sflags, start, osz, asz = struct.unpack_from("<IQQQ", sub, off)
                            it["segs"].append((sflags, start, osz, asz))
                elif stag == "adlr":
                    it["adlr"] = struct.unpack_from("<I", sub, 0)[0]
            items.append(it)

    for it in items:
        rn = it["rawName"]
        it["isGarbage"] = (it["flags"] == 0 and rn == "0a784000b881a52857d00317f545af36")
        it["isDecoy"] = (rn == "startup.tjs")
        if rn in hnfn_by_md5:
            it["resolvedName"] = hnfn_by_md5[rn]
            it["nameSource"] = "hnfn_md5"
            it["md5Matched"] = True
        elif it["isDecoy"]:
            it["resolvedName"] = "startup.tjs"
            it["nameSource"] = "plain_info"
            it["md5Matched"] = False
        elif len(hnfn_by_adlr.get(it["adlr"], [])) == 1:
            it["resolvedName"] = hnfn_by_adlr[it["adlr"]][0]
            it["nameSource"] = "hnfn_adlr"
            it["md5Matched"] = False
        else:
            it["resolvedName"] = None
            it["nameSource"] = "unresolved"
            it["md5Matched"] = False
    return items, hnfn_count


def stream_decrypt_entry(fh, cx: CxDecryptor, it: dict, out_fh=None) -> tuple[int, bytes]:
    encrypted = ((it["flags"] & 0x80000000) != 0) and (not it["isDecoy"])
    adler = 1
    head = bytearray()
    logical_pos = 0
    CHUNK = 4 * 1024 * 1024

    for sflags, start, osz, asz in it["segs"]:
        fh.seek(start)
        if sflags & 7:
            raw = zlib.decompress(fh.read(asz))
            dec = cx.decrypt_chunk(it["adlr"], logical_pos, raw) if encrypted else raw
            adler = zlib.adler32(dec, adler) & MASK32
            if len(head) < 64:
                head.extend(dec[: 64 - len(head)])
            if out_fh is not None:
                out_fh.write(dec)
            logical_pos += len(dec)
        else:
            rem = osz
            while rem > 0:
                chunk = fh.read(min(CHUNK, rem))
                if not chunk:
                    break
                dec = cx.decrypt_chunk(it["adlr"], logical_pos, chunk) if encrypted else chunk
                adler = zlib.adler32(dec, adler) & MASK32
                if len(head) < 64:
                    head.extend(dec[: 64 - len(head)])
                if out_fh is not None:
                    out_fh.write(dec)
                logical_pos += len(dec)
                rem -= len(chunk)
    return adler, bytes(head)


def detect_magic(h: bytes) -> tuple[str, int, int]:
    w = hh = 0
    if len(h) < 4:
        return "EMPTY_OR_TINY", 0, 0
    if len(h) >= 24 and h[:4] == b"\x89PNG":
        w, hh = struct.unpack_from(">II", h, 16)
        return "PNG", w, hh
    if h[:6] == b"TLG5.0":
        if len(h) >= 20:
            w, hh = struct.unpack_from("<II", h, 12)
        return "TLG5", w, hh
    if h[:6] == b"TLG6.0":
        return "TLG6", 0, 0
    if h[:11] == b"TLG0.0\x00sds\x1a":
        return "TLG0_SDS", 0, 0
    if h[:3] == b"\xff\xd8\xff":
        return "JPEG", 0, 0
    if h[:4] == b"PSB\x00":
        return "PSB", 0, 0
    if h[:4] == b"mdf\x00":
        return "MDF", 0, 0
    if h[:7] == b"TJS2100":
        return "TJS2100", 0, 0
    if h[:7] == b"TJS/ns0":
        return "TJS_NS0", 0, 0
    if h[:7] == b"TJS/4s0":
        return "TJS_4S0", 0, 0
    if h[:2] == b"\xfe\xfe" and h[2] in (0, 1, 2) and h[3] == 0xFF:
        return "SIMPLE_CRYPT", 0, 0
    if h[:4] == b"OggS":
        if b"OpusHead" in h:
            return "OGG_OPUS", 0, 0
        if b"vorbis" in h:
            return "OGG_VORBIS", 0, 0
        return "OGG", 0, 0
    if h[:4] == b"\x30\x26\xb2\x75":
        return "WMV_ASF", 0, 0
    if len(h) >= 8 and h[4:8] == b"ftyp":
        return "MP4", 0, 0
    if h[:4] == b"AJPM":
        return "AJPM", 0, 0
    if h[:4] == b"OTTO":
        return "OTF", 0, 0
    if h[:4] == b"\x00\x01\x00\x00":
        return "TTF", 0, 0
    if h[:4] == b"RIFF":
        return "RIFF", 0, 0
    if h[:2] == b"\xff\xfe":
        return "UTF16LE_TEXT", 0, 0
    if h[:3] == b"\xef\xbb\xbf":
        return "UTF8_BOM_TEXT", 0, 0
    if h[:4] == b"8BPS":
        return "PSD", 0, 0
    if all(b in (9, 10, 13) or 32 <= b <= 126 for b in h[:32]):
        return "ASCII_TEXT", 0, 0
    return "BIN_" + h[:4].hex().upper(), 0, 0


def should_extract_in_probe(arc: str, it: dict) -> bool:
    if it["isGarbage"]:
        return False
    if arc == "steam.xp3":
        return True
    nm = (it["resolvedName"] or "").lower()
    if arc == "evimage.xp3":
        return nm == "ev103a.png"
    if arc == "fgimage.xp3":
        return nm.endswith((".txt", ".tjs", ".csv", ".ini", ".stand", ".sinfo", ".pbd", ".asd"))
    if arc == "data.xp3":
        if nm.endswith((".ogg", ".opus", ".wav", ".wmv", ".mp4", ".amv")):
            return False
        return it["origSize"] <= 20 * 1024 * 1024
    return False


def cmd_selftest():
    cx = CxDecryptor.from_file()
    raw = (WORK_ROOT / "probe" / "sample_ev103a.enc").read_bytes()
    adlr = 0xD5B2B5BB
    dec = cx.decrypt_chunk(adlr, 0, raw)
    calc = zlib.adler32(dec) & MASK32
    out_p = WORK_ROOT / "probe" / "selftest_ev103a.png"
    out_p.write_bytes(dec)
    magic, w, h = detect_magic(dec[:64])
    print(f"SELFTEST magic={magic} {w}x{h} adlr=0x{calc:08x} expect=0x{adlr:08x} match={calc == adlr}")
    sys.exit(0 if calc == adlr else 2)


def cmd_probe():
    cx = CxDecryptor.from_file()
    STOP0_DIR.mkdir(parents=True, exist_ok=True)
    PROBE_EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

    summary_list = []
    name_map = {}
    verify_pools: dict[str, list[dict]] = {}

    for arc in BASE_ARCHIVES:
        arc_path = GAME_ROOT / arc
        if not arc_path.exists():
            continue
        items, hnfn_count = read_xp3_index(arc_path)
        magic_counts = collections.Counter()
        real_count = md5_hits = hnfn_adlr_hits = unresolved = 0
        adlr_checked = adlr_passed = extracted = 0
        map_entries = []
        pool = []
        check_full = (arc != "voice.xp3")

        with arc_path.open("rb") as fh:
            for it in items:
                if not it["isGarbage"]:
                    real_count += 1
                    if it["md5Matched"]:
                        md5_hits += 1
                    elif it["nameSource"] == "hnfn_adlr":
                        hnfn_adlr_hits += 1
                    elif not it["isDecoy"]:
                        unresolved += 1
                    if not it["isDecoy"]:
                        pool.append(it)

                do_verify = (not it["isGarbage"]) and (check_full or adlr_checked < 10)
                do_extract = should_extract_in_probe(arc, it)
                magic = "SKIPPED"
                w = h = 0
                adlr_ok = None
                head_hex = ""

                if do_verify or do_extract:
                    out_fh = None
                    if do_extract:
                        rel = (it["resolvedName"] or f"__idx_{it['index']:05d}.bin").replace("\\", "/").lstrip("/")
                        out_p = PROBE_EXTRACT_DIR / arc[:-4] / rel
                        out_p.parent.mkdir(parents=True, exist_ok=True)
                        out_fh = out_p.open("wb")
                    try:
                        calc, head = stream_decrypt_entry(fh, cx, it, out_fh)
                        adlr_checked += 1
                        adlr_ok = (calc == it["adlr"])
                        if adlr_ok:
                            adlr_passed += 1
                        magic, w, h = detect_magic(head)
                        head_hex = head[:16].hex()
                        if do_extract:
                            extracted += 1
                    finally:
                        if out_fh is not None:
                            out_fh.close()

                magic_counts[magic] += 1
                map_entries.append({
                    "index": it["index"],
                    "fallbackId": f"{arc}#{it['index']}",
                    "rawName": it["rawName"],
                    "resolvedName": it["resolvedName"],
                    "nameSource": it["nameSource"],
                    "md5Matched": it["md5Matched"],
                    "isGarbage": it["isGarbage"],
                    "isDecoy": it["isDecoy"],
                    "flags": it["flags"],
                    "origSize": it["origSize"],
                    "arcSize": it["arcSize"],
                    "adlr": f"0x{it['adlr']:08x}",
                    "adlrChecked": adlr_ok is not None,
                    "adlrOk": adlr_ok,
                    "magic": magic,
                    "width": w,
                    "height": h,
                    "headHex": head_hex,
                })

        if arc != "voice.xp3":
            verify_pools[arc] = pool
        name_map[arc] = map_entries
        summary_list.append({
            "archive": arc,
            "fileSize": arc_path.stat().st_size,
            "totalEntries": len(items),
            "hnfnCount": hnfn_count,
            "realEntries": real_count,
            "md5Matched": md5_hits,
            "hnfnAdlrMatched": hnfn_adlr_hits,
            "unresolved": unresolved,
            "adlerChecked": adlr_checked,
            "adlerPassed": adlr_passed,
            "extractedInProbe": extracted,
            "magicCounts": dict(magic_counts),
        })
        print(
            f"{arc}: total={len(items)} real={real_count} md5={md5_hits}/{real_count} "
            f"adler={adlr_passed}/{adlr_checked} extracted={extracted} magics={dict(magic_counts)}"
        )

    # Random 20 real entries verification (fixed seed, explicitly includes ev103a.png)
    rng = random.Random(20261121)
    quotas = [("data.xp3", 6), ("evimage.xp3", 5), ("fgimage.xp3", 5), ("video.xp3", 2), ("steam.xp3", 2)]
    verify_entries = []
    v_pass = 0
    for arc, q in quotas:
        pool = verify_pools.get(arc, [])
        picked_idx = set()
        selected = []
        if arc == "evimage.xp3":
            for it in pool:
                if (it["resolvedName"] or "").lower() == "ev103a.png":
                    selected.append(it)
                    picked_idx.add(it["index"])
                    break
        while len(selected) < min(q, len(pool)):
            cand = rng.choice(pool)
            if cand["index"] not in picked_idx:
                picked_idx.add(cand["index"])
                selected.append(cand)
        with (GAME_ROOT / arc).open("rb") as fh:
            for it in selected:
                calc, head = stream_decrypt_entry(fh, cx, it, None)
                ok = (calc == it["adlr"])
                if ok:
                    v_pass += 1
                magic, w, h = detect_magic(head)
                verify_entries.append({
                    "archive": arc,
                    "index": it["index"],
                    "fallbackId": f"{arc}#{it['index']}",
                    "resolvedName": it["resolvedName"],
                    "origSize": it["origSize"],
                    "expectedAdler": f"0x{it['adlr']:08x}",
                    "computedAdler": f"0x{calc:08x}",
                    "adlerOk": ok,
                    "magic": magic,
                    "width": w,
                    "height": h,
                    "headHex": head[:16].hex(),
                })

    (STOP0_DIR / "probed_archives_summary.json").write_text(
        json.dumps(summary_list, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (STOP0_DIR / "name-map.json").write_text(
        json.dumps(name_map, ensure_ascii=False), encoding="utf-8"
    )
    (STOP0_DIR / "verification_20_entries.json").write_text(
        json.dumps(
            {"seed": 20261121, "total": len(verify_entries), "passed": v_pass, "entries": verify_entries},
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"VERIFY20: {v_pass}/{len(verify_entries)} PASSED")
    sys.exit(0 if v_pass == len(verify_entries) else 2)


def cmd_extract(archive: str, out_dir: str, selector: str):
    if "adult" in archive.lower():
        raise SystemExit("REFUSED: adult archives are forbidden.")
    cx = CxDecryptor.from_file()
    arc_path = GAME_ROOT / archive
    items, _ = read_xp3_index(arc_path)
    out_root = Path(out_dir)
    out_root.mkdir(parents=True, exist_ok=True)

    want_all = selector.upper() == "ALL"
    want_idx: set[int] = set()
    want_names: set[str] = set()
    if not want_all:
        if selector.startswith("@"):
            toks = Path(selector[1:]).read_text(encoding="utf-8").splitlines()
        else:
            toks = selector.split(",")
        for tok in toks:
            t = tok.strip()
            if not t or t.startswith("#"):
                continue
            if t.isdigit():
                want_idx.add(int(t))
            else:
                want_names.add(t.replace("\\", "/").lower())

    ok = fail = 0
    with arc_path.open("rb") as fh:
        for it in items:
            if it["isGarbage"]:
                continue
            rel = (it["resolvedName"] or "").replace("\\", "/")
            if not want_all:
                if (
                    it["index"] not in want_idx
                    and rel.lower() not in want_names
                    and Path(rel).name.lower() not in want_names
                ):
                    continue
            dst = out_root / (rel.lstrip("/") if rel else f"__idx_{it['index']:05d}.bin")
            dst.parent.mkdir(parents=True, exist_ok=True)
            with dst.open("wb") as out_fh:
                calc, _ = stream_decrypt_entry(fh, cx, it, out_fh)
            if calc == it["adlr"]:
                ok += 1
            else:
                fail += 1
                print(f"ADLER MISMATCH {archive}#{it['index']} ({rel}): got 0x{calc:08x} expect 0x{it['adlr']:08x}")
    print(f"EXTRACT {archive}: ok={ok} fail={fail}")
    sys.exit(0 if fail == 0 else 2)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[1].lower()
    if cmd == "selftest":
        cmd_selftest()
    elif cmd == "probe":
        cmd_probe()
    elif cmd == "extract" and len(sys.argv) == 5:
        cmd_extract(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print(__doc__)
        sys.exit(1)
