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
    "アルテシア": "阿尔特西亚",
    "結那": "结那",
    "テオドール": "西奥多",
    "クリスネイア": "克莉丝涅娅",
    "ヴァシレウス": "瓦西琉斯",
    "ソフィーティア": "苏菲堤雅",
    "・ソフィーティア": "・苏菲堤雅",
    "結那＆テオ": "结那＆西奥多",
    "幼アルテシア": "幼年阿尔特西亚",
    "幼クリスネイア": "幼年克莉丝涅娅",
    "幼テオドール": "幼年西奥多",
    "希亜": "希亚",
    "春風": "春风",
    "蓮夜": "莲夜",
    "沙月": "沙月",
    "天": "天",
    "都": "都",
    "翔": "翔",
    "スマホ": "手机",
    "タブレット": "平板",
    "店員": "店员",
    "監視員": "监视员",
    "看守": "看守",
    "老婦": "老妇",
    "運転手": "司机",
    "研究員Ａ": "研究员A",
    "研究員Ｂ": "研究员B",
    "強盗Ａ": "强盗A",
    "強盗Ｂ": "强盗B",
    "強盗Ｃ": "强盗C",
    "強盗Ｄ": "强盗D",
    "強盗Ｅ": "强盗E",
    "男従者Ａ": "男从者A",
    "男従者Ｂ": "男从者B",
    "男従者Ｃ": "男从者C",
    "女従者Ａ": "女从者A",
    "女従者Ｂ": "女从者B",
    "モブ男Ａ": "路人男A",
    "モブ男Ｂ": "路人男B",
    "モブ男Ｃ": "路人男C",
    "モブ女Ａ": "路人女A",
    "モブ女Ｂ": "路人女B",
    "暴走ユーザーＡ": "暴走使用者A",
    "暴走ユーザーＢ": "暴走使用者B",
    "暴走ユーザーＣ": "暴走使用者C",
    "暴走ユーザーＤ": "暴走使用者D",
    "魔導兵Ａ": "魔导兵A",
    "魔導兵Ｂ": "魔导兵B",
    "魔導兵Ｃ": "魔导兵C",
    "魔導兵Ｄ": "魔导兵D",
    "CN河本": "河本",
    "イーリス": "伊莉丝",
    "レナ": "蕾娜",
    "レナ２号": "蕾娜2号",
}


ASCII_WORD_END = re.compile(r"[A-Za-z0-9]$")
ASCII_WORD_START = re.compile(r"^[A-Za-z0-9]")


def normalize_speaker(speaker: str) -> str:
    s = (speaker or "").replace("\u3000", "").strip()
    if s.startswith("CN") and len(s) > 2:
        s = s[2:].strip()
    s = SPEAKER_FIXES.get(s, s)
    return s.translate(FULLWIDTH_ALNUM)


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
