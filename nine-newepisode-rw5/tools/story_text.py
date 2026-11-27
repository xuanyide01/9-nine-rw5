"""Normalize 9-nine- SCN Chinese patch text: fix patch mistranslations, Zhuyin leaks, inline tags, and PC line breaks."""
import re

FULLWIDTH_ALNUM = str.maketrans(
    "０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
)

INLINE_TAG_RE = re.compile(r"%[^;]*;")

PATCH_FIXES = (
    ("用户", "使用者"),
    ("世界的文本", "世界的文字"),
    ("扭曲的文本", "扭曲的文字"),
    ("三级年生", "三年级生"),
    ("香阪", "香坂"),
    ("ㄒㄧㄤㄅㄢˇㄔㄨㄣㄈㄥ", "xiāngbǎn chūnfēng"),
    ("ㄐㄧㄝˊㄔㄥˊㄒㄧㄧㄚˇ", "jiéchéng xīyǎ"),
    ("ㄒㄧㄤㄅㄢˇ", "xiāngbǎn"),
    ("ㄔㄨㄣㄈㄥ", "chūnfēng"),
    ("ㄐㄧㄝˊㄔㄥˊ", "jiéchéng"),
    ("ㄒㄧㄧㄚˇ", "xīyǎ"),
    ("ㄒㄧㄧㄚ", "xīyǎ"),
    # Missed raw-JP lines inside Ep3 / Ep4 Chinese patch slot
    ("「そ、そんな……、どうして……」", "「怎、怎么会……为什么……」"),
    ("「それは私が預かるわ」", "「那个就由我保管了」"),
    ("店内に入り、案内してもらった席につく。", "走进店内，在店员的引导下入座。"),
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
    "CN河本": "河本",
    "イーリス": "伊莉丝",
    "レナ": "蕾娜",
    "レナ２号": "蕾娜2号",
    "希亜・蓮夜": "希亚・莲夜",
    "希亜・春風・蓮夜": "希亚・春风・莲夜",
    "翔・希亜": "翔・希亚",
    "翔・レナ": "翔・蕾娜",
    "女生徒": "女学生",
    "暴走した男": "暴走的男人",
    "暴走した女": "暴走的女人",
    "感染した学生": "被感染的学生",
    "感染したサラリーマン": "被感染的上班族",
    "感染した女学生": "被感染的女学生",
}

ASCII_WORD_END = re.compile(r"[A-Za-z0-9]$")
ASCII_WORD_START = re.compile(r"^[A-Za-z0-9]")


def normalize_speaker(speaker: str) -> str:
    s = (speaker or "").replace("\u3000", "").strip()
    if s.startswith("CN") and len(s) > 2:
        s = s[2:].strip()
    return SPEAKER_FIXES.get(s, s)


def normalize_dialogue(text: str) -> str:
    s = (
        (text or "")
        .replace("\\n", "\n")
        .replace("\\%", "%")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\u00a0", " ")
        .replace("\ufffd", "…")
        .replace("$f.name;", "Nine")
        .strip("\ufeff\u200b\n")
    )
    s = INLINE_TAG_RE.sub("", s)
    for bad, good in PATCH_FIXES:
        s = s.replace(bad, good)
    s = s.translate(FULLWIDTH_ALNUM)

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
