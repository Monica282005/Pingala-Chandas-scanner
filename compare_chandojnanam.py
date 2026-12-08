"""Step 7: run Chandojnanam (the 'chanda' library) on the same verses and compare it with our tool.

In Colab, run first in a separate cell:   !pip install chanda
Needs in the same folder: scansion.py, meters.py, verses.csv, results.csv (from evaluate.py)
Run:   !python compare_chandojnanam.py
       held-out set: !python compare_chandojnanam.py heldout_verses.csv heldout_results.csv heldout_comparison.csv
Output: comparison.csv and a summary printed on screen.

How Chandojnanam is called: analyze_line() on each line, as shown in its README.
Lines: Anushtubh padas (8 syllables) are joined in pairs into half-verses, because Chandojnanam
identifies Anushtubh on a 16-syllable line. Longer padas (Mandakranta) are one line each.
Both tools are scored the same way: a verse counts only if its meter is found on every line.
"""
import csv
import sys
from collections import Counter

from chanda import analyze_line
from scansion import scan
from meters import split_padas

# our label -> part of Chandojnanam's Devanagari meter name
NAME = {"Anushtubh": "अनुष्टु", "Mandakranta": "मन्दाक्रान्त"}


def lines_of(verse):
    padas = split_padas(verse)
    if all(len(scan(p)) <= 9 for p in padas):          # Anushtubh-like: join padas in pairs
        return [" ".join(padas[i:i + 2]) for i in range(0, len(padas), 2)]
    return padas


def line_names(line):
    """All meter names Chandojnanam gives for one line ([] if none)."""
    try:
        r = analyze_line(line)
        return [name for name, _ in r.chanda] if r.chanda else []
    except Exception as e:                               # keep going if one line fails
        print("   error on line:", line, "->", e)
        return []


def chandojnanam_check(verse, true):
    """Score Chandojnanam the same way as our tool.
    Returns (strict, lenient, lines_ok, n_lines, names):
      strict  = the true meter is named on EVERY line  (same rule as our tool: all padas must match)
      lenient = the true meter is named on at least one line"""
    part = NAME[true]
    lines = lines_of(verse)
    names = [line_names(l) for l in lines]
    ok = [any(part in n for n in ns) for ns in names]
    shown = " / ".join(",".join(ns) if ns else "none" for ns in names)
    return all(ok), any(ok), sum(ok), len(lines), shown


def main():
    vfile, rfile, out = (sys.argv[1:4] + ["verses.csv", "results.csv", "comparison.csv"][len(sys.argv[1:4]):])
    verses = list(csv.DictReader(open(vfile, encoding="utf-8-sig")))
    ours = {r["id"]: r for r in csv.DictReader(open(rfile, encoding="utf-8-sig"))}
    ours_key = next(k for k in next(iter(ours.values())).keys() if k.lower().startswith("pred"))

    rows = []
    n, our_ok, cj_strict, cj_len = Counter(), Counter(), Counter(), Counter()
    both = Counter()
    lines_ok = lines_all = 0
    for v in verses:
        true = v["meter"].strip()
        strict, lenient, lok, lall, shown = chandojnanam_check(v["verse"], true)
        our = ours[v["id"]][ours_key]
        b = (our == true)
        n[true] += 1
        our_ok[true] += b
        cj_strict[true] += strict
        cj_len[true] += lenient
        lines_ok += lok
        lines_all += lall
        both[(strict, b)] += 1
        rows.append({"id": v["id"], "source": v["source"], "true": true, "ours": our,
                     "ours_correct": b, "cj_all_lines": strict, "cj_lines_ok": f"{lok}/{lall}",
                     "cj_names_per_line": shown})

    total = sum(n.values())
    print("Scoring: a verse is correct only if the true meter is found on EVERY line/pada (both tools).\n")
    print(f"{'Meter':<14}{'Verses':>7}{'Ours':>15}{'Chandojnanam':>17}")
    for m in n:
        print(f"{m:<14}{n[m]:>7}{our_ok[m]:>8} ({our_ok[m]/n[m]:.1%}){cj_strict[m]:>9} ({cj_strict[m]/n[m]:.1%})")
    so, sc = sum(our_ok.values()), sum(cj_strict.values())
    print(f"{'Total':<14}{total:>7}{so:>8} ({so/total:.1%}){sc:>9} ({sc/total:.1%})")
    sl = sum(cj_len.values())
    print(f"\nChandojnanam, lenient (true meter on at least one line): {sl} ({sl/total:.1%})")
    print(f"Chandojnanam, lines with the true meter: {lines_ok}/{lines_all} ({lines_ok/lines_all:.1%})")

    print("\nBoth correct:", both[(True, True)],
          " Only ours correct:", both[(False, True)],
          " Only Chandojnanam correct:", both[(True, False)],
          " Both wrong:", both[(False, False)])

    print("\nVerses where the tools disagree (Chandojnanam names per line):")
    for r in rows:
        if r["ours_correct"] != r["cj_all_lines"]:
            print(f"  #{r['id']} {r['source']}: ours {r['ours']}, Chandojnanam lines ok {r['cj_lines_ok']}: "
                  f"{r['cj_names_per_line']}")

    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("\nSaved", out)


if __name__ == "__main__":
    main()
