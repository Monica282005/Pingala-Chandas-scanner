"""Step 9: build heldout_verses.csv - NEW verses that were never used while building the tool.

The code (scansion.py, meters.py) is frozen: nothing is changed after seeing these verses.
Inputs : data/gita_heldout_raw.txt  (Gita chapters 4-5, sanskritdocuments.org, pasted as is)
         data/megha_heldout_raw.txt (Meghaduta 1.31 onwards, Wikisource, pasted as is) - optional
Rules  : the same as build_dataset.py
         - Gita: a verse = the lines before its number (॥ ४-१॥). Speaker lines (... उवाच), headings and
           colophons are skipped. Two lines of 16 + 16 syllables = Anushtubh. Other shapes are set aside.
         - Meghaduta: same halant repair (clean_megha) as build_dataset.py, label Mandakranta.
         - Any verse already in verses.csv is excluded.
Output : heldout_verses.csv, heldout_set_aside.csv
"""
import csv
import os
import re

from scansion import scan
from build_dataset import strip_marks, clean_megha

DIG = str.maketrans("०१२३४५६७८९", "0123456789")
SKIP = re.compile(r"वाच\s*।?\s*$|^अथ |ध्यायः|ॐ तत्सदिति|ब्रह्मविद्यायां|श्रीकृष्णार्जुनसंवादे")


def read_gita(path):
    verses, cur = [], []
    for ln in open(path, encoding="utf-8"):
        ln = re.sub(r"\([^)]*\)", "", ln).strip()       # drop variant readings in brackets
        if not ln or SKIP.search(ln):
            continue
        cur.append(ln)
        m = re.search(r"॥\s*([०-९]+)-([०-९]+)\s*॥", ln)
        if m:
            src = f"Gita {m.group(1).translate(DIG)}.{m.group(2).translate(DIG)}"
            verses.append((src, [strip_marks(x) for x in cur]))
            cur = []
    return verses


def read_megha(path):
    verses, cur = [], []
    for ln in open(path, encoding="utf-8"):
        ln = ln.strip()
        if not ln:
            continue
        cur.append(ln)
        m = re.search(r"॥\s*१\.([०-९]+)\s*॥", ln)
        if m:
            n = int(m.group(1).translate(DIG))
            verses.append((f"Meghaduta 1.{n}", [clean_megha(strip_marks(x)) for x in cur]))
            cur = []
    return verses


def main():
    used = {r["source"] for r in csv.DictReader(open("verses.csv", encoding="utf-8-sig"))}
    rows, aside = [], []
    for src, lines in read_gita("data/gita_heldout_raw.txt"):
        if src in used:
            aside.append((src, "already in verses.csv", " | ".join(lines)))
            continue
        lens = [len(scan(l)) for l in lines]
        if len(lines) == 2 and lens == [16, 16]:
            rows.append((src, "Anushtubh", " | ".join(lines)))
        else:
            aside.append((src, f"shape {lens}", " | ".join(lines)))
    mpath = "data/megha_heldout_raw.txt"
    if os.path.exists(mpath):
        for src, lines in read_megha(mpath):
            if src in used:
                aside.append((src, "already in verses.csv", " | ".join(lines)))
            else:
                rows.append((src, "Mandakranta", " | ".join(lines)))

    with open("heldout_verses.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "source", "meter", "verse"])
        for i, (s, m, v) in enumerate(rows, 1):
            w.writerow([f"H{i}", s, m, v])
    with open("heldout_set_aside.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["source", "reason", "verse"])
        w.writerows(aside)
    from collections import Counter
    print("heldout_verses.csv:", len(rows), dict(Counter(m for _, m, _ in rows)))
    print("set aside:", [(s, r) for s, r, _ in aside])


if __name__ == "__main__":
    main()
