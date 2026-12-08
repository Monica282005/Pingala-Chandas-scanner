"""Step 3: identify the meter (chanda) of a verse from its laghu/guru pattern.

Needs scan() from scansion.py. In Colab: run the scansion.py cell first, then this cell.
Run locally: keep scansion.py in the same folder.
"""
import re

try:
    scan                                  # already defined (Colab: scansion.py cell was run)
except NameError:
    from scansion import scan             # running from files

# X = either laghu or guru.  Strings are the pattern of ONE pada (same for all four padas).
# A list means odd and even padas differ (pada 1,3 use the first, pada 2,4 the second).
# A tuple means several alternative templates (any one may match).
METERS = {
    # Anushtubh: syllables 5-7 decide. Odd padas: pathya ya (LGG), viparita-pathya ja (LGL), and the vipula
    # forms na (LLL), bha (GLL), ra (GLG), ma (GGG). Even padas: ja (LGL) only. 8th syllable is free.
    # (Vrttaratnakara 2.21-2.30; see also Chandojnanam.)
    "Anushtubh":        [("XXXXLGGX", "XXXXLGLX", "XXXXLLLX", "XXXXGLLX", "XXXXGLGX", "XXXXGGGX"),
                         ("XXXXLGLX",)],
    "Indravajra":       "GGLGGLLGLGG",
    "Upendravajra":     "LGLGGLLGLGG",
    "Shalini":          "GGGGGLGGLGG",
    "Vasantatilaka":    "GGLGLLLGLLGLGG",
    "Bhujangaprayata":  "LGGLGGLGGLGG",
    "Mandakranta":      "GGGGLLLLLGGLGGLGG",
    "Shardulavikridita": "GGGLLGLGLLLGGGLGGLG",
    # Added after the main evaluation (Step 10). Gana formulas: Shikharini ya ma na sa bha la ga,
    # Malini na na ma ya ya, Sragdhara ma ra bha na ya ya ya. Checked against Chandojnanam's meter table.
    "Shikharini":       "LGGGGGLLLLLGGLLLG",
    "Malini":           "LLLLLLGGGLGGLGG",
    "Sragdhara":        "GGGGLGGLLLLLLGGLGGLGG",
}


def template_for(name, pada_index):
    t = METERS[name]
    return t[pada_index % 2] if isinstance(t, list) else t


def alternatives(template):
    return (template,) if isinstance(template, str) else tuple(template)


def template_length(name):
    t = METERS[name]
    t = t[0] if isinstance(t, list) else t
    return len(alternatives(t)[0])


def matches(pattern, template):
    """Exact match with any alternative; if the last syllable is laghu, also try it as guru (pada-final rule)."""
    def ok(p, tpl):
        return len(p) == len(tpl) and all(t in ("X", c) for t, c in zip(tpl, p))
    return any(ok(pattern, t) or (pattern.endswith("L") and ok(pattern[:-1] + "G", t))
               for t in alternatives(template))


def edit_distance(pattern, template):
    """Levenshtein distance (smallest over the alternatives); an X in the template matches anything."""
    return min(_edit(pattern, t) for t in alternatives(template))


def _edit(pattern, template):
    m, n = len(pattern), len(template)
    d = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        d[i][0] = i
    for j in range(n + 1):
        d[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if template[j - 1] in ("X", pattern[i - 1]) else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
    return d[m][n]


def split_padas(text):
    return [p.strip() for p in re.split(r"[\n।॥|/]+", text) if p.strip()]


def identify(text):
    padas = split_padas(text)
    patterns = [scan(p) for p in padas]
    per_pada = []
    for i, pat in enumerate(patterns):
        per_pada.append([n for n in METERS if matches(pat, template_for(n, i))])

    for p, pat, found in zip(padas, patterns, per_pada):
        print(f"  {p}\n     {pat} ({len(pat)} syllables) -> {found or 'no exact match'}")

    common = set(METERS)
    for found in per_pada:
        common &= set(found)
    result = [n for n in METERS if n in common]

    # Upajati = a mix of Indravajra and Upendravajra pada by pada
    iu = {"Indravajra", "Upendravajra"}
    if all(iu & set(f) for f in per_pada) and not (
            "Indravajra" in common or "Upendravajra" in common):
        result.append("Upajati")

    if result:
        print("  METER:", ", ".join(result))
        return result

    scores = []
    for n in METERS:
        cost = sum(edit_distance(pat, template_for(n, i)) for i, pat in enumerate(patterns))
        scores.append((cost, n))
    scores.sort()
    print("  No exact match. Closest meters (total edits):", scores[:3])
    return []


if __name__ == "__main__":
    verses = {
        "Bhagavad Gita 1.1": "धर्मक्षेत्रे कुरुक्षेत्रे\nसमवेता युयुत्सवः\nमामकाः पाण्डवाश्चैव\nकिमकुर्वत सञ्जय",
        "Meghaduta 1": "कश्चित्कान्ताविरहगुरुणा स्वाधिकारात्प्रमत्तः\nशापेनास्तङ्गमितमहिमा वर्षभोग्येण भर्तुः\nयक्षश्चक्रे जनकतनयास्नानपुण्योदकेषु\nस्निग्धच्छायातरुषु वसतिं रामगिर्याश्रमेषु",
        "Sarasvati stotra": "या कुन्देन्दुतुषारहारधवला या शुभ्रवस्त्रावृता\nया वीणावरदण्डमण्डितकरा या श्वेतपद्मासना\nया ब्रह्माच्युतशङ्करप्रभृतिभिर्देवैः सदा पूजिता\nसा मां पातु सरस्वती भगवती निःशेषजाड्यापहा",
        "Matrubhumi prayer": "नमस्ते सदा वत्सले मातृभूमे\nत्वया हिन्दुभूमे सुखं वर्धितोऽहम्\nमहामङ्गले पुण्यभूमे त्वदर्थे\nपतत्वेष कायो नमस्ते नमस्ते",
    }
    for name, v in verses.items():
        print(name)
        identify(v)
        print()
