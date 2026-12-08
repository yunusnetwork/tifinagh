"""tifinagh.py - Latin (Prasse spelling) -> Tifinagh by region. Python twin of tifinagh.js.

    convert(text, variety="gof", finals=False, spaces=True) -> str
    python tifinagh.py [words...]     # a few words in every variety
    python tifinagh.py vectors        # tests/vectors.json, then: node tests/parity.mjs

The letter table is read from tifinagh.js (between /*TABLES_START*/ and /*TABLES_END*/), so there is ONE table; the rules
below stay line-for-line equivalent to word() / sign() in the JS file (the parity test proves it).
"""
import json
import re
import sys
import unicodedata as ud
from functools import lru_cache
from pathlib import Path

JS = Path(__file__).with_name("tifinagh.js")
PLAIN = {"ṃ": "m", "ṛ": "r", "ḳ": "k", "ḥ": "h", "ṇ": "n", "ḷ": "l", "ḅ": "b", "ẉ": "w", "ḵ": "k", "j": "ž", "c": "č", "ğ": "ǧ", "ǵ": "ǧ"}
VOW = "aăâeêəiîoôuûĕŏŭĭáéíóú"
FIN_A, FIN_I, FIN_U = "aăâá", "ieêîĭéí", "uoôûŏŭóú"
FALL = {"ṭ": ["t"], "č": ["t"], "ḍ": ["d"], "ǧ": ["g", "d"], "ẓ": ["z"], "ž": ["z", "ẓ"], "z": ["ẓ", "ž"], "ṣ": ["s"],
        "ŋ": ["n"], "ɲ": ["n"], "g": ["ǧ"]}


@lru_cache(maxsize=1)
def tables():
    t = JS.read_text(encoding="utf-8")
    body = t[t.index("/*TABLES_START*/"):t.index("/*TABLES_END*/")]
    return json.loads(body[body.index("{"):body.rindex("}") + 1])


def is_letter(c):
    return ud.category(c).startswith("L")


def letters(w):
    w = ud.normalize("NFD", w).lower().replace("f̣", "f")
    w = re.sub("[̀́̋̏]", "", w)                       # stress accents (Heath's á à ȁ) off
    w = w.replace("æ", "ə").replace("ɑ", "a").replace("ɛ", "e").replace("ɔ", "o")
    w = re.sub("[ʸˀʔ`´]", "", w)
    return list(ud.normalize("NFC", w))


def sign(m, ch):
    if ch in m:
        return m[ch]
    if ch in PLAIN:
        return sign(m, PLAIN[ch])
    for f in FALL.get(ch, []):
        if f in m:
            return m[f]
    return tables()["gof"]["map"].get(ch)


def word(w, v, finals):
    T = tables()[v]
    m = T["map"]
    L = letters(re.sub(r"[-_'’ʼ]", "", w))
    out, lat, prev, i = [], [], None, 0
    while i < len(L):
        ch = L[i]
        if ch in VOW:
            last = not any(is_letter(c) for c in L[i + 1:])
            if last:
                if ch in FIN_A or (T.get("vdot") and not finals and (ch in FIN_I or ch in FIN_U)):
                    out.append(m["a"]); lat.append("")
                elif finals and ch in FIN_I:
                    out.append(m["y"]); lat.append("")
                elif finals and ch in FIN_U:
                    out.append(m["w"]); lat.append("")
            prev = None
            i += 1
            continue
        if not is_letter(ch):
            out.append(ch); lat.append("")
            prev = None
            i += 1
            continue
        if ch in "tdḍ" and i + 2 < len(L) and L[i + 1] == ch and L[i + 2] == "y":
            i += 1
            continue
        if ch in "tdḍ" and i + 1 < len(L) and L[i + 1] == "y" and (L[i + 2] if i + 2 < len(L) else "") in VOW:
            pal = "č" if ch == "t" else "ǧ"
            if pal in m:
                ch = pal
            i += 1
        s = sign(m, ch) or ch
        i += 1
        if s == prev:
            continue
        prev = s
        if T.get("slant") and ch == "n" and lat and lat[-1] in T["slant"]["after"]:      # Masqueray: n beside | or ǁ slanted
            s = T["slant"]["sign"]
        out.append(s)
        lat.append(PLAIN.get(ch, ch))
    n = len(out)                                       # word-final ligature (Masqueray: nt rt lt st ḍt nk)
    if T.get("lig") and n >= 2 and lat[-1] and lat[-2] and (lat[-2] + lat[-1]) in T["lig"]:
        out[n - 2:] = [T["lig"][lat[-2] + lat[-1]]]
    return "".join(out)


def convert(text, variety="gof", finals=False, spaces=True):
    if variety not in tables():
        variety = "gof"
    res = []
    for p in re.split(r"(\s+)", text or ""):
        if not p:
            continue
        if p.isspace():
            if spaces:
                res.append(" ")
            continue
        res.append("/".join(word(q, variety, finals) for q in p.split("/")))    # 'sg/pl' = two words
    return "".join(res)


def vectors(n=20000, seed=1):
    """Random Tamajaq-like words and phrases -> tests/vectors.json, checked against the JS converter by tests/parity.mjs."""
    import random
    r = random.Random(seed)
    cons = list("bdḍfgǧɣhḥklmnqrsṣštṭwxyzẓžŋčcj") + ["ty", "dy", "tty", "ṃ", "ṇ", "ḷ"]
    vows = list("aăâeəiouêîôû")
    def w():
        s = "" if r.random() < .5 else r.choice(vows)
        for _ in range(r.randint(1, 5)):
            c = r.choice(cons)
            s += c + (c if r.random() < .15 else "") + (r.choice(vows) if r.random() < .7 else "")
        if r.random() < .15:
            s += "-" + r.choice(["net", "as", "du", "in", "tu"])
        if r.random() < .05:
            s += "/" + w()
        return s
    vs = list(tables())
    out = []
    for i in range(n):
        txt = " ".join(w() for _ in range(r.randint(1, 4)))
        v, fin, sp = r.choice(vs), r.random() < .5, r.random() < .7
        out.append([txt, v, fin, sp, convert(txt, v, fin, sp)])
    Path(__file__).with_name("tests").joinpath("vectors.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(len(out), "vectors written")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a and a[0] == "vectors":
        vectors()
    else:
        words = a or ["tamajaq", "tifinaɣ", "aləs", "tamṭəṭ", "ăttyu", "əššin", "aɣălak", "ăkâtab", "tidit", "ma təxallăkă ?"]
        for v, T in tables().items():
            print(f"{T['name']:28s}", " · ".join(f"{w}={convert(w, v)}" for w in words))
        print("finals on, no spaces (gof):", convert("ma təxallăkă ? ăddu", "gof", finals=True, spaces=False))
