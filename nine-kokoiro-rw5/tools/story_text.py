"""Normalize 9-nine- SCN Chinese patch text: fix patch mistranslations, Zhuyin leaks, and reflow PC line breaks."""
import re

FULLWIDTH_ALNUM = str.maketrans(
    "０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
)

PATCH_FIXES = (
    # OpenCC blind glossary overwrites from base official TW translation
    ("用户", "使用者"),
    ("世界的文本", "世界的文字"),
    ("扭曲的文本", "扭曲的文字"),
    # Patch/base typos & Taiwanese usage cleanup
    ("三级年生", "三年级生"),
    ("香阪", "香坂"),
    # Unconverted Taiwanese Zhuyin phonetics for Katakana character names
    ("ㄒㄧㄤㄅㄢˇㄔㄨㄣㄈㄥ", "xiāngbǎn chūnfēng"),
    ("ㄐㄧㄝˊㄔㄥˊㄒㄧㄧㄚˇ", "jiéchéng xīyǎ"),
    ("ㄒㄧㄤㄅㄢˇ", "xiāngbǎn"),
    ("ㄔㄨㄣㄈㄥ", "chūnfēng"),
    ("ㄐㄧㄝˊㄔㄥˊ", "jiéchéng"),
    ("ㄒㄧㄧㄚˇ", "xīyǎ"),
    ("ㄒㄧㄧㄚ", "xīyǎ"),
)

SPEAKER_FIXES = {
    "ㄔㄨㄣㄈㄥ": "chūnfēng",
    "ㄒㄧㄧㄚ": "xīyǎ",
    "ソフィーティア": "苏菲堤雅",
    "・ソフィーティア": "・苏菲堤雅",
    "春風": "春风",
    "希亜": "希亚",
    "都の祖父": "都的祖父",
    "狂った男子生徒": "发狂的男学生",
}

ASCII_WORD_END = re.compile(r"[A-Za-z0-9]$")
ASCII_WORD_START = re.compile(r"^[A-Za-z0-9]")


def normalize_speaker(speaker: str) -> str:
    s = (speaker or "").strip()
    return SPEAKER_FIXES.get(s, s)


def normalize_dialogue(text: str) -> str:
    s = (
        (text or "")
        .replace("\\n", "\n")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\u00a0", " ")
        .replace("\ufffd", "…")
        .strip("\ufeff\u200b\n")
    )
    for bad, good in PATCH_FIXES:
        s = s.replace(bad, good)
    s = s.translate(FULLWIDTH_ALNUM)

    # Reflow PC hardcoded 24-col soft linebreaks and leading full-width indent spaces
    # so the 432px watch wraps naturally at 16/13 chars with kinsoku rules.
    parts = [seg.strip(" \t\u3000") for seg in s.split("\n")]
    parts = [p for p in parts if p]
    if not parts:
        return ""
    out = parts[0]
    for nxt in parts[1:]:
        if out.endswith(("」", "』")) and nxt.startswith(("「", "『", "（")):
            out += "\n" + nxt
        elif ASCII_WORD_END.search(out) and ASCII_WORD_START.search(nxt):
            out += " " + nxt
        else:
            out += nxt
    out = out.replace("\u3000", " ")
    out = re.sub(r" {2,}", " ", out)
    return out.strip()
