"""Step 12: build stotra_verses.csv - real verses for the other meters, from stotras written in one meter.

The code (scansion.py, meters.py) is not changed after seeing these verses.
Each raw text in data/ is pasted as is from sanskritdocuments.org / Wikisource.
A verse = the non-empty lines up to its number (॥ १॥). Headings (lines under 8 syllables),
'extra verses' sections (अधिकश्लोकाः),
variant readings in brackets and 'var ...' notes are removed. Label = the meter the whole text is written in.
Output: stotra_verses.csv
"""
import csv
import os
import re

from scansion import scan
from build_dataset import strip_marks

DIG = str.maketrans("०१२३४५६७८९", "0123456789")

# raw file, source name, meter of the whole text
TEXTS = [
    ("data/saundaryalahari_raw.txt", "Saundaryalahari", "Shikharini"),
    ("data/karavalamba_raw.txt", "Lakshminrsimha Karavalamba", "Vasantatilaka"),
    ("data/subrahmanya_bhujangam_raw.txt", "Subrahmanya Bhujangam", "Bhujangaprayata"),
    # Bhujangaprayatashtakam (the title names the meter): two padas of 12 per line
    ("data/bhujangaprayatashtakam_raw.txt", "Bhujangaprayatashtakam", "Bhujangaprayata", 12),
    # Shivaparadhakshamapana: only the verses with the refrain क्षन्तव्यो मेऽपराधः (1-11) are labelled;
    # 12-18 have no refrain and other meters, not stated in the source.
    ("data/shivaparadha_raw.txt", "Shivaparadhakshamapana", "Sragdhara", None, 10 ** 6, "क्षन्तव्यो"),
    # Raghuvamsha 2: each line is a half-verse (2 padas of 11); verses 1-74 only (75 closes the canto
    # in another meter, not stated in the source). Upajati = the Indravajra/Upendravajra family.
    ("data/raghuvamsha2_raw.txt", "Raghuvamsha 2", "Upajati", 11, 74),
]


def clean(line):
    line = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", line)   # variant readings in () or []
    line = re.sub(r"\bvar\b.*$", "", line)            # 'var ...' notes
    return line


def read_text(path, name, split=None):
    verses, cur = [], []
    for ln in open(path, encoding="utf-8"):
        if "अधिकश्लोक" in ln:                          # 'extra verses' added later: not part of the text
            break
        ln = clean(ln).strip()
        if not ln:
            continue
        m = re.search(r"॥\s*(?:[०-९0-9]+[.\-]+)?([०-९0-9]+)\s*(?:॥|$)", ln)
        body = re.sub(r"[0-9]+", "", strip_marks(ln)).strip()
        if split and not re.search(r"[।॥]", ln):        # in half-verse texts every verse line ends in a danda
            body = ""
        if body and len(scan(body)) >= 8:
            if split:                                   # a line holding two padas: cut by syllable count
                a, b = cut_after(body, split)
                cur += [a, b]
            else:
                cur.append(body)
        if m:
            verses.append((f"{name} {int(m.group(1).translate(DIG))}", cur))
            cur = []
    return verses


CONS = {chr(c) for c in range(0x0915, 0x093A)}
VOWEL_IND = set("अआइईउऊऋॠऌएऐओऔ")
MATRA = {chr(c) for c in range(0x093E, 0x094D)} | {"\u0962", "\u0963"}


def cut_after(text, n):
    """Split text after its n-th syllable (vowel + any anusvara/visarga). Used where one source line holds
    two padas (Raghuvamsha). Trailing consonants go to the next pada, where they do not count."""
    count, i = 0, 0
    while i < len(text):
        ch = text[i]
        is_vowel = False
        if ch in CONS:
            nxt = text[i + 1] if i + 1 < len(text) else ""
            if nxt == "\u094d":
                i += 2; continue
            if nxt in MATRA:
                i += 1
            is_vowel = True
        elif ch in VOWEL_IND:
            is_vowel = True
        i += 1
        if is_vowel:
            while i < len(text) and text[i] in "\u0902\u0903":
                i += 1
            count += 1
            if count == n:
                return text[:i].strip(" -"), text[i:].strip(" -")
    return text, ""


def main():
    rows, unlabelled = [], []
    for entry in TEXTS:
        path, name, meter = entry[:3]
        split = entry[3] if len(entry) > 3 else None
        last = entry[4] if len(entry) > 4 else 10 ** 6
        if not os.path.exists(path):
            continue
        need = entry[5] if len(entry) > 5 else None
        vs = [(s_, l) for s_, l in read_text(path, name, split) if int(s_.split()[-1]) <= last
              and (need is None or any(need in x for x in l))]
        print(f"{name}: {len(vs)} verses, pada counts {sorted(set(len(l) for _, l in vs))}")
        for src, lines in vs:
            rows.append((src, meter, " | ".join(lines)))
    with open("stotra_verses.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "source", "meter", "verse"])
        for i, (s, m, v) in enumerate(rows, 1):
            w.writerow([f"S{i}", s, m, v])
    print("stotra_verses.csv:", len(rows))


if __name__ == "__main__":
    main()
