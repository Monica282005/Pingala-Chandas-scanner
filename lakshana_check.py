"""Step 5: use Kedarabhatta's Vrttaratnakara (GRETIL, chapter 3) as an independent check.

Part A: expand each meter's gana formula from the text and compare with the METERS templates in meters.py.
Part B: take the defining line of each meter (it is one pada written in that meter), convert IAST -> Devanagari,
        scan it, and write lakshana_verses.csv (labels come from the text itself).
Needs scansion.py and meters.py in the same folder.
"""
import csv
from scansion import scan
from meters import METERS, split_padas, template_for, matches

# gana letters -> pattern (Vrttaratnakara 1.7).  g = guru, l = laghu
GANA = {"m": "GGG", "y": "LGG", "r": "GLG", "s": "LLG",
        "t": "GGL", "j": "LGL", "b": "GLL", "n": "LLL", "g": "G", "l": "L"}

# meter -> (verse id in the text, gana formula as read from the text, defining line in IAST)
LAKSHANA = {
    "Indravajra":        ("kedv_3.28", "ttjgg",   "syādindravajrā yadi tau jagau gaḥ"),
    "Upendravajra":      ("kedv_3.29", "jtjgg",   "upendravajrā jatajāstato gau"),
    "Shalini":           ("kedv_3.34", "mttgg",   "śālinyuktā mtau tagau go 'bdhilokaiḥ"),
    "Bhujangaprayata":   ("kedv_3.55", "yyyy",    "bhujaṅgaprayātaṃ bhavedyaiścatubhiḥ"),
    "Vasantatilaka":     ("kedv_3.79", "tbjjgg",  "uktā vasantatilakā tabhajā jagau gaḥ"),
    "Mandakranta":       ("kedv_3.97", "mbnttgg", "mandākrāntā jaladhiṣaḍagairmbhaunatau tād guru cet"),
    "Shardulavikridita": ("kedv_3.101", "msjsttg", "sūryāśvairmasajastatāḥ saguravaḥ śārdūlavikrīḍitam"),
}

# ---------- IAST -> Devanagari (just enough for GRETIL's romanisation) ----------
VOW = {"a": ("अ", ""), "ā": ("आ", "ा"), "i": ("इ", "ि"), "ī": ("ई", "ी"), "u": ("उ", "ु"),
       "ū": ("ऊ", "ू"), "ṛ": ("ऋ", "ृ"), "ṝ": ("ॠ", "ॄ"), "e": ("ए", "े"), "ai": ("ऐ", "ै"),
       "o": ("ओ", "ो"), "au": ("औ", "ौ")}
CON = {"kh": "ख", "gh": "घ", "ch": "छ", "jh": "झ", "ṭh": "ठ", "ḍh": "ढ", "th": "थ", "dh": "ध",
       "ph": "फ", "bh": "भ", "k": "क", "g": "ग", "ṅ": "ङ", "c": "च", "j": "ज", "ñ": "ञ",
       "ṭ": "ट", "ḍ": "ड", "ṇ": "ण", "t": "त", "d": "द", "n": "न", "p": "प", "b": "ब",
       "m": "म", "y": "य", "r": "र", "l": "ल", "v": "व", "ś": "श", "ṣ": "ष", "s": "स", "h": "ह"}
OTHER = {"ṃ": "ं", "ḥ": "ः", "'": "ऽ"}


def to_devanagari(text):
    """IAST (GRETIL style) -> Devanagari. A consonant with no vowel after it gets a virama."""
    out, i, pending = [], 0, False        # pending = a consonant is waiting for its vowel
    def take(table):
        for L in (2, 1):
            if text[i:i + L] in table:
                return text[i:i + L]
        return None
    while i < len(text):
        c = take(CON)
        if c:
            if pending:
                out.append("\u094d")
            out.append(CON[c]); pending = True; i += len(c); continue
        v = take(VOW)
        if v:
            ind, mat = VOW[v]
            out.append(mat if pending else ind)
            pending = False; i += len(v); continue
        if pending:                       # space, anusvara, visarga, avagraha...: close the consonant
            if text[i] not in ("\u1e43", "\u1e25"):
                out.append("\u094d")
            pending = False
        out.append(OTHER.get(text[i], text[i])); i += 1
    if pending:
        out.append("\u094d")
    return "".join(out)


def main():
    print("Part A: do the gana formulas in the text give the same templates as meters.py?")
    for name, (vid, formula, _) in LAKSHANA.items():
        expanded = "".join(GANA[ch] for ch in formula)
        mine = METERS[name]
        mine = mine if isinstance(mine, str) else "/".join(mine)
        print(f"  {name:18s} {vid:10s} {expanded}  {'OK' if expanded == mine else 'DIFFERENT: ' + mine}")

    print("\nPart B: scan the defining line of each meter")
    rows = []
    for k, (name, (vid, _, iast)) in enumerate(LAKSHANA.items(), 1):
        dev = to_devanagari(iast)
        pat = scan(dev)
        ok = matches(pat, template_for(name, 0))
        print(f"  {name:18s} {dev}\n     {pat} ({len(pat)})  fits {name}: {ok}")
        rows.append({"id": f"L{k}", "source": f"Vrttaratnakara {vid.replace('kedv_', '')}",
                     "meter": name, "verse": dev})
    with open("lakshana_verses.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "source", "meter", "verse"])
        w.writeheader(); w.writerows(rows)
    print("\nSaved lakshana_verses.csv")


if __name__ == "__main__":
    main()
