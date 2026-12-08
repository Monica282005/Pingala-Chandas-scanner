"""Step 4: evaluate the meter identifier on verses.csv.

Needs scansion.py and meters.py in the same folder as this file and verses.csv.
In Colab: upload the 4 files (left sidebar > folder icon) and run:  %run evaluate.py
Locally:  python evaluate.py

Outputs (printed and saved): overall accuracy, per-meter accuracy, confusion matrix,
and a list of wrong verses with a reason. Also writes results.csv and confusion_matrix.csv.
"""
import csv
import sys
from collections import Counter, defaultdict

from scansion import scan
from meters import METERS, template_for, matches, edit_distance, split_padas, template_length

CSV_FILE = sys.argv[1] if len(sys.argv) > 1 else "verses.csv"


def pada_patterns(verse):
    """Scan each line of the verse. A verse of 2 lines with 16 syllables each is two half-verses (Anushtubh style):
    it is scanned as a whole (so conjuncts across the pada break count) and then cut 8 + 8."""
    lines = split_padas(verse)
    out = []
    for line in lines:
        p = scan(line)
        out += [p[:8], p[8:]] if (len(lines) == 2 and len(p) == 16) else [p]
    return out


def classify(verse):
    """Same logic as meters.identify(), but silent. Returns (meters_found, patterns, closest)."""
    patterns = pada_patterns(verse)
    padas = patterns
    per_pada = [[n for n in METERS if matches(pat, template_for(n, i))]
                for i, pat in enumerate(patterns)]

    common = set(METERS)
    for found in per_pada:
        common &= set(found)
    result = [n for n in METERS if n in common]

    iu = {"Indravajra", "Upendravajra"}
    if per_pada and all(iu & set(f) for f in per_pada) and not (
            "Indravajra" in common or "Upendravajra" in common):
        result.append("Upajati")

    closest = []
    if not result:
        scores = sorted((sum(edit_distance(p, template_for(n, i)) for i, p in enumerate(patterns)), n)
                        for n in METERS)
        closest = scores[:3]
    return result, patterns, closest


def reason(true, patterns, found, closest):
    """Short human-readable explanation of a failure (check each one by hand for the paper)."""
    lengths = [len(p) for p in patterns]
    if not found:
        want = template_length(true) if true in METERS else None
        if want is not None and any(l != want for l in lengths):
            return f"pada syllable counts {lengths}, {true} needs {want}: likely a copy error or a scansion error"
        return f"no template matched; closest {closest[0][1]} ({closest[0][0]} edits)"
    if true not in found:
        return f"scan fits {'/'.join(found)} but label is {true}: label or meter template needs checking"
    return f"ambiguous: fits {'/'.join(found)}"


def main():
    with open(CSV_FILE, encoding="utf-8-sig", newline="") as f:
        rows = [{k.strip(): v for k, v in r.items()} for r in csv.DictReader(f)]

    results, confusion = [], defaultdict(Counter)
    per_total, per_ok = Counter(), Counter()

    for r in rows:
        true = r["meter"].strip()
        found, patterns, closest = classify(r["verse"])
        if len(found) == 1:
            pred = found[0]
        elif len(found) > 1:
            pred = "Ambiguous(" + "/".join(found) + ")"
        else:
            pred = "No match"
        correct = (found == [true])          # strict: exactly one answer and it is right
        per_total[true] += 1
        per_ok[true] += correct
        confusion[true][pred] += 1
        results.append({
            "id": r["id"], "source": r["source"], "true": true, "predicted": pred,
            "correct": correct, "patterns": " | ".join(patterns),
            "reason": "" if correct else reason(true, patterns, found, closest),
        })

    total, ok = len(results), sum(x["correct"] for x in results)
    print(f"Verses: {total}   Correct: {ok}   Accuracy: {100 * ok / total:.1f}%\n")

    print("Per-meter accuracy")
    for m in sorted(per_total):
        print(f"  {m:20s} {per_ok[m]:3d}/{per_total[m]:3d}  {100 * per_ok[m] / per_total[m]:.1f}%")

    labels = sorted({*confusion} | {p for c in confusion.values() for p in c})
    print("\nConfusion matrix (rows = true meter, columns = predicted)")
    print(" " * 20 + "".join(f"{l[:12]:>14s}" for l in labels))
    for t in sorted(confusion):
        print(f"{t:20s}" + "".join(f"{confusion[t][l]:14d}" for l in labels))

    wrong = [x for x in results if not x["correct"]]
    print(f"\nWrong verses: {len(wrong)}")
    for x in wrong:
        print(f"  #{x['id']} {x['source']}: true {x['true']}, got {x['predicted']}\n     {x['reason']}")

    with open("results.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)
    with open("confusion_matrix.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["true \\ predicted"] + labels)
        for t in sorted(confusion):
            w.writerow([t] + [confusion[t][l] for l in labels])
    print("\nSaved results.csv and confusion_matrix.csv")


if __name__ == "__main__":
    main()
