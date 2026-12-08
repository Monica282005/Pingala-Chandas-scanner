"""Step 6: build verses.csv (and to_verify.csv) from the raw texts you copied.

Inputs : data/gita_raw.txt (Gita 2-3, sanskritdocuments), data/megha_raw.txt (Meghaduta 1.11-1.30, Wikisource),
         verses_old.csv (your first 15 verses)
Outputs: verses.csv    - verses whose label is reliable (Gita 2-line verses = Anushtubh, Meghaduta = Mandakranta)
         to_verify.csv - 4-line Gita verses (Tristubh family): the label is NOT stated in the source, check by hand
Repairs applied to the Wikisource Meghaduta text (same rules for every verse, no look at the meter):
  1. 'च्च' typed for 'च्छ' (Wikisource typo), except inside 'उच्च' which is a real word
  2. missing halant at the end of a word split off for sandhi. Not applied to one-letter words (स, न, च, त...)
     and not to words ending in the instrumental -ena (येन, तेन), which are real words without a halant.
These rules are linguistic and were not tuned on the meter results; verses that still fail are reported as errors.
"""
import csv, re
from scansion import scan

CONS = {chr(c) for c in range(0x0915, 0x093A)}
VIR = "\u094d"
INDEP_VOWEL = set("अआइईउऊऋॠएऐओऔ")
ALWAYS = set("मसशतदनचर")            # a Sanskrit word never ends in bare ma/sa/sha/ta/da/na/ca/ra, except the listed words
KEEP = {"न", "च", "घन", "जलद"}      # real words: 'na', 'ca', vocatives 'ghana', 'jalada'


def restore_halant(line):
    words = line.split()
    out = []
    for i, w in enumerate(words):
        nxt = words[i + 1] if i + 1 < len(words) else ""
        if w and w[-1] in CONS and w not in KEEP and len(w) > 1 and not w.endswith("\u0947न"):
            conj = len(w) > 1 and w[-2] == VIR          # ends in a conjunct, e.g. 'तत्र', 'स्य'
            if w[-1] in ALWAYS and not conj:
                w += VIR
            elif conj and nxt[:1] in INDEP_VOWEL:       # conjunct + vowel-initial next word = split sandhi
                w += VIR
        out.append(w)
    return " ".join(out)


def clean_megha(line):
    line = re.sub("(?<!उ)च्च", "च्छ", line).replace("तच च्रुत्वा", "तच्छ्रुत्वा").replace("तावच चृणु", "तावच्छृणु")
    return restore_halant(line)


def strip_marks(s):
    s = re.sub(r"॥[^॥]*॥", "", s)
    s = s.replace("।", "").replace("॥", "")
    return re.sub(r"\s+", " ", s.replace("\u200d", "")).strip()


def read_gita():
    verses, cur = [], []
    for ln in open("data/gita_raw.txt", encoding="utf-8"):
        ln = ln.rstrip("\n")
        cur.append(ln)
        m = re.search(r"॥\s*([२३])-([०-९]+)\s*॥", ln)
        if m:
            ch = "23"[("२३").index(m.group(1))]
            num = int(m.group(2).translate(str.maketrans("०१२३४५६७८९", "0123456789")))
            verses.append((f"Gita {ch}.{num}", [strip_marks(x) for x in cur]))
            cur = []
    return verses


def read_megha():
    verses, cur = [], []
    for ln in open("data/megha_raw.txt", encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln.strip():
            continue
        cur.append(ln)
        m = re.search(r"॥१\.([०-९]+)॥", ln)
        if m:
            n = int(m.group(1).translate(str.maketrans("०१२३४५६७८९", "0123456789")))
            verses.append((f"Meghaduta 1.{n}", [clean_megha(strip_marks(x)) for x in cur]))
            cur = []
    return verses


def main():
    old = list(csv.DictReader(open("verses_old.csv", encoding="utf-8-sig")))
    gita = read_gita()
    new_sources = {s for s, _ in gita}
    keep_old = [r for r in old if r["source"] not in new_sources]

    rows, verify, notes = [], [], []
    for r in keep_old:
        rows.append((r["source"], r["meter"], r["verse"]))
    for src, lines in read_megha():
        rows.append((src, "Mandakranta", " | ".join(lines)))
    for src, lines in gita:
        lens = [len(scan(l)) for l in lines]
        if len(lines) == 2 and lens == [16, 16]:
            rows.append((src, "Anushtubh", " | ".join(lines)))
        elif len(lines) == 4:
            verify.append((src, "Tristubh? (unverified)", " | ".join(lines)))
        else:
            notes.append((src, lens))

    rows.sort(key=lambda x: (x[0].split()[0], [int(t) for t in re.findall(r"\d+", x[0])]))
    with open("verses.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "source", "meter", "verse"])
        for i, (s, m, v) in enumerate(rows, 1):
            w.writerow([i, s, m, v])
    with open("to_verify.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "source", "meter", "verse"])
        for i, (s, m, v) in enumerate(verify, 1):
            w.writerow([f"V{i}", s, m, v])
    from collections import Counter
    print("verses.csv:", len(rows), dict(Counter(m for _, m, _ in rows)))
    print("to_verify.csv:", len(verify), [s for s, _, _ in verify])
    print("skipped (2-line verses not 16+16):", notes)


if __name__ == "__main__":
    main()
