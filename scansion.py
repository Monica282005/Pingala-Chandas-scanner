"""Step 1: Devanagari -> syllables -> laghu (L) / guru (G).

Rules used (standard Sanskrit prosody):
  - guru if the vowel is long (ā ī ū ṝ e ai o au)
  - guru if the vowel is followed by anusvara or visarga
  - guru if a short vowel is followed by 2+ consonants (conjunct), even across a word break
  - otherwise laghu
The last syllable of a pada is NOT forced to guru (matches Chandojnanam's approach).
"""

CONSONANTS = {chr(c) for c in range(0x0915, 0x093A)}          # क .. ह
VIRAMA = "\u094d"
MATRA_SHORT = {"\u093f", "\u0941", "\u0943"}                  # ि ु ृ
MATRA_LONG = {"\u093e", "\u0940", "\u0942", "\u0944",         # ा ी ू ॄ
              "\u0947", "\u0948", "\u094b", "\u094c"}         # े ै ो ौ
IND_SHORT = {"अ", "इ", "उ", "ऋ", "ऌ"}
IND_LONG = {"आ", "ई", "ऊ", "ॠ", "ए", "ऐ", "ओ", "औ"}
MARKS = {"\u0902", "\u0903"}                                  # anusvara, visarga


def tokenize(text):
    """Return a list of ('C',), ('V', is_long) and ('M',) tokens."""
    toks, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch in CONSONANTS:
            toks.append(("C",))
            nxt = text[i + 1] if i + 1 < n else ""
            if nxt == VIRAMA:
                i += 1                       # consonant without a vowel
            elif nxt in MATRA_SHORT:
                toks.append(("V", False)); i += 1
            elif nxt in MATRA_LONG:
                toks.append(("V", True)); i += 1
            else:
                toks.append(("V", False))    # inherent short 'a'
        elif ch in IND_SHORT:
            toks.append(("V", False))
        elif ch in IND_LONG:
            toks.append(("V", True))
        elif ch in MARKS:
            toks.append(("M",))
        i += 1                               # spaces, dandas etc. are skipped
    return toks


def scan(text):
    """Return a string of L/G, one letter per syllable. Accepts Devanagari or IAST."""
    from iast import is_iast, to_devanagari
    if is_iast(text):
        text = to_devanagari(text)
    toks = tokenize(text)
    v_idx = [k for k, t in enumerate(toks) if t[0] == "V"]
    out = []
    for pos, k in enumerate(v_idx):
        is_long = toks[k][1]
        end = v_idx[pos + 1] if pos + 1 < len(v_idx) else len(toks)
        after = toks[k + 1:end]
        has_mark = any(t[0] == "M" for t in after)
        n_cons = sum(1 for t in after if t[0] == "C")
        out.append("G" if (is_long or has_mark or n_cons >= 2) else "L")
    return "".join(out)


if __name__ == "__main__":
    pada1 = "धर्मक्षेत्रे कुरुक्षेत्रे"
    pada2 = "समवेता युयुत्सवः"
    print(pada1, scan(pada1))   # expect GGGGLGGG
    print(pada2, scan(pada2))   # expect LLGGLGLG
