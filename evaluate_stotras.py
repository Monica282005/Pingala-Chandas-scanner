"""Step 13: evaluate the unchanged tool on stotra_verses.csv (real verses for the other meters).

Same rule as evaluate.py (the tool must return exactly the true meter), with one family rule:
a verse labelled Upajati (Raghuvamsha 2) is correct if the tool says Upajati, Indravajra or Upendravajra,
because an Upajati verse whose four padas happen to be all Indravajra IS an Indravajra verse.
Run:   python evaluate_stotras.py
Output: stotra_results.csv
"""
import csv
from collections import Counter

import evaluate

FAMILY = {"Upajati": {"Upajati", "Indravajra", "Upendravajra"}}


def main():
    verses = list(csv.DictReader(open("stotra_verses.csv", encoding="utf-8-sig")))
    ok, n, rows, fam = Counter(), Counter(), [], Counter()
    for v in verses:
        true = v["meter"]
        found, pats, closest = evaluate.classify(v["verse"])
        good = found == [true] or (true in FAMILY and len(found) == 1 and found[0] in FAMILY[true])
        n[true] += 1
        ok[true] += good
        if true in FAMILY and good:
            fam[found[0]] += 1
        reason = "" if good else evaluate.reason(true, pats, found, closest)
        rows.append({"id": v["id"], "source": v["source"], "true": true,
                     "predicted": "/".join(found) or "No match", "correct": good,
                     "patterns": " | ".join(pats), "reason": reason})

    print(f"{'Meter':<18}{'Verses':>7}{'Correct':>9}{'Accuracy':>10}")
    for m in sorted(n):
        print(f"{m:<18}{n[m]:>7}{ok[m]:>9}{ok[m]/n[m]:>10.1%}")
    t, c = sum(n.values()), sum(ok.values())
    print(f"{'Total':<18}{t:>7}{c:>9}{c/t:>10.1%}")
    if fam:
        print("\nUpajati verses identified as:", dict(fam))
    print("\nWrong verses:")
    for r in rows:
        if not r["correct"]:
            print(f"  {r['source']}: true {r['true']}, got {r['predicted']}\n     {r['reason']}")

    with open("stotra_results.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("\nSaved stotra_results.csv")


if __name__ == "__main__":
    main()
