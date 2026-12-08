"""Step 11: IAST input. Convert IAST (romanised Sanskrit, GRETIL style) to Devanagari and back.

scan() in scansion.py calls to_devanagari() automatically when the text is in Roman letters,
so identify() and evaluate.py accept IAST as well as Devanagari.

Also accepts: upper case, decomposed accents (a + combining macron), ṁ for anusvāra, m̐ for candrabindu,
ḷ / ḹ, and the avagraha written as ' or ’.
Run this file to test it: python iast.py
"""
import unicodedata

VOW = {"a": ("अ", ""), "ā": ("आ", "ा"), "i": ("इ", "ि"), "ī": ("ई", "ी"), "u": ("उ", "ु"),
       "ū": ("ऊ", "ू"), "ṛ": ("ऋ", "ृ"), "ṝ": ("ॠ", "ॄ"), "ḷ": ("ऌ", "ॢ"), "ḹ": ("ॡ", "ॣ"),
       "e": ("ए", "े"), "ai": ("ऐ", "ै"), "o": ("ओ", "ो"), "au": ("औ", "ौ")}
CON = {"kh": "ख", "gh": "घ", "ch": "छ", "jh": "झ", "ṭh": "ठ", "ḍh": "ढ", "th": "थ", "dh": "ध",
       "ph": "फ", "bh": "भ", "k": "क", "g": "ग", "ṅ": "ङ", "c": "च", "j": "ज", "ñ": "ञ",
       "ṭ": "ट", "ḍ": "ड", "ṇ": "ण", "t": "त", "d": "द", "n": "न", "p": "प", "b": "ब",
       "m": "म", "y": "य", "r": "र", "l": "ल", "v": "व", "ś": "श", "ṣ": "ष", "s": "स", "h": "ह"}
OTHER = {"ṃ": "ं", "ṁ": "ं", "ḥ": "ः", "'": "ऽ", "’": "ऽ", "m̐": "ँ", "|": "।", "||": "॥"}
VIRAMA = "्"


def is_iast(text):
    """True if the text has Roman letters (so it should be converted before scanning)."""
    return any("a" <= c.lower() <= "z" for c in text)


def to_devanagari(text):
    """IAST -> Devanagari. A consonant with no vowel after it gets a virama."""
    text = unicodedata.normalize("NFC", text).lower()
    out, i, pending = [], 0, False        # pending = a consonant is waiting for its vowel

    def take(table):
        for size in (2, 1):
            if text[i:i + size] in table:
                return text[i:i + size]
        return None

    while i < len(text):
        o = take({"m̐": 1})
        if o:                              # candrabindu
            if pending:
                out.append(VIRAMA)
            out.append("ँ"); pending = False; i += len(o); continue
        c = take(CON)
        if c:
            if pending:
                out.append(VIRAMA)
            out.append(CON[c]); pending = True; i += len(c); continue
        v = take(VOW)
        if v:
            ind, mat = VOW[v]
            out.append(mat if pending else ind)
            pending = False; i += len(v); continue
        if pending:                        # space, anusvara, visarga, avagraha...: close the consonant
            if text[i] not in ("ṃ", "ṁ", "ḥ"):
                out.append(VIRAMA)
            pending = False
        o = take(OTHER)
        if o:
            out.append(OTHER[o]); i += len(o); continue
        out.append(text[i]); i += 1
    if pending:
        out.append(VIRAMA)
    return "".join(out)


# ---------- Devanagari -> IAST (used for testing, and to print results in IAST) ----------
D_CON = {v: k for k, v in CON.items()}
D_IND = {ind: k for k, (ind, mat) in VOW.items()}
D_MAT = {mat: k for k, (ind, mat) in VOW.items() if mat}
D_OTHER = {"ं": "ṃ", "ः": "ḥ", "ऽ": "'", "ँ": "m̐", "।": "|", "॥": "||"}


def to_iast(text):
    out, i = [], 0
    text = text.replace("‍", "").replace("‌", "")
    while i < len(text):
        ch = text[i]
        if ch in D_CON:
            out.append(D_CON[ch])
            nxt = text[i + 1] if i + 1 < len(text) else ""
            if nxt == VIRAMA:
                i += 2; continue
            if nxt in D_MAT:
                out.append(D_MAT[nxt]); i += 2; continue
            out.append("a"); i += 1; continue
        if ch in D_IND:
            out.append(D_IND[ch])
        else:
            out.append(D_OTHER.get(ch, ch))
        i += 1
    return "".join(out)


if __name__ == "__main__":
    import csv
    from scansion import scan
    from meters import split_padas

    tests = ["dharmakṣetre kurukṣetre samavetā yuyutsavaḥ",
             "DHARMAKṢETRE KURUKṢETRE",
             "kaścitkāntāvirahaguruṇā svādhikārāt pramattaḥ",
             "mā́" if False else "māṁ te saṅgo 'stvakarmaṇi"]
    for t in tests:
        print(f"{t:<50} -> {to_devanagari(t):<40} {scan(t)}")

    # Round trip on every verse: Devanagari -> IAST -> scan must equal the Devanagari scan
    total = same = 0
    for f in ("verses.csv", "heldout_verses.csv"):
        try:
            rows = list(csv.DictReader(open(f, encoding="utf-8-sig")))
        except FileNotFoundError:
            continue
        for r in rows:
            for p in split_padas(r["verse"]):
                total += 1
                same += scan(p) == scan(to_iast(p))
    print(f"\nRound trip (Devanagari -> IAST -> scan) agrees on {same}/{total} lines")
