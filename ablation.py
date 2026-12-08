"""Step 8: ablation study and noise test on verses.csv.

Part A (ablation): switch off one rule at a time and measure accuracy.
Part B (fuzzy fallback): how often the closest meter by edit distance is the true meter.
Part C (noise): add random typos to each verse and measure exact and fuzzy accuracy.

Needs: scansion.py, meters.py, evaluate.py, verses.csv in the same folder. No extra packages.
Run:   python ablation.py        (in Colab: !python ablation.py)
Output: printed tables, and ablation_results.csv
"""
import csv
import random

import evaluate
import meters
from scansion import scan as full_scan

VERSES = list(csv.DictReader(open("verses.csv", encoding="utf-8-sig")))
ORIG_ANUSHTUBH = meters.METERS["Anushtubh"]
ORIG_MATCHES = evaluate.matches


def accuracy(verses=VERSES):
    """Exact accuracy: the tool must return exactly the true meter."""
    ok = {}
    for v in verses:
        found, _, _ = evaluate.classify(v["verse"])
        ok.setdefault(v["meter"], []).append(found == [v["meter"]])
    per = {m: (sum(x), len(x)) for m, x in ok.items()}
    total = sum(c for c, _ in per.values()), sum(n for _, n in per.values())
    return per, total


def fuzzy_top1(verses=VERSES):
    """Closest meter by total edit distance (exact match = distance 0) equals the true meter."""
    hits = 0
    for v in verses:
        pats = evaluate.pada_patterns(v["verse"])
        best = min((sum(meters.edit_distance(p, meters.template_for(n, i)) for i, p in enumerate(pats)), n)
                   for n in meters.METERS)
        hits += best[1] == v["meter"]
    return hits, len(verses)


def matches_no_final_rule(pattern, template):
    """Exact match only: the last laghu of a pada is NOT allowed to count as guru."""
    def ok(p, tpl):
        return len(p) == len(tpl) and all(t in ("X", c) for t, c in zip(tpl, p))
    return any(ok(pattern, t) for t in meters.alternatives(template))


def scan_word_by_word(text):
    """Scan each word separately: a conjunct at the start of the next word no longer makes the syllable before it heavy."""
    return "".join(full_scan(w) for w in text.split())


def fmt(per, total):
    a = per.get("Anushtubh", (0, 0))
    m = per.get("Mandakranta", (0, 0))
    return (f"{a[0]:>3}/{a[1]} {a[0]/a[1]:6.1%}   {m[0]:>2}/{m[1]} {m[0]/m[1]:6.1%}   "
            f"{total[0]:>3}/{total[1]} {total[0]/total[1]:6.1%}")


def reset():
    meters.METERS["Anushtubh"] = ORIG_ANUSHTUBH
    evaluate.matches = ORIG_MATCHES
    evaluate.scan = full_scan


# ---------- noise ----------
DEV = [chr(c) for c in range(0x0900, 0x0980)]
VOWEL_SIGNS = ["ा", "ि", "ी", "ु", "ू", "े", "ै", "ो", "ौ"]


def corrupt(text, k, rng):
    """Apply k random typos to Devanagari letters: delete, duplicate, or swap a vowel sign."""
    chars = list(text)
    for _ in range(k):
        idx = [i for i, c in enumerate(chars) if "ऀ" <= c <= "ॿ"]
        if not idx:
            break
        i = rng.choice(idx)
        op = rng.choice(["delete", "duplicate", "vowel"])
        if op == "delete":
            del chars[i]
        elif op == "duplicate":
            chars.insert(i, chars[i])
        else:
            chars[i] = rng.choice(VOWEL_SIGNS) if chars[i] in VOWEL_SIGNS else chars[i] + rng.choice(VOWEL_SIGNS)
    return "".join(chars)


def main():
    rows = []
    head = f"{'Setting':<46}{'Anushtubh':>16}{'Mandakranta':>16}{'Total':>16}"

    print("Part A: ablation (exact identification)\n" + head)
    settings = [
        ("Full model", lambda: None),
        ("No vipula (odd pada: ya or ja only)",
         lambda: meters.METERS.__setitem__("Anushtubh", [("XXXXLGGX", "XXXXLGLX"), ("XXXXLGLX",)])),
        ("No vipula, strict pathya (odd pada: ya only)",
         lambda: meters.METERS.__setitem__("Anushtubh", [("XXXXLGGX",), ("XXXXLGLX",)])),
        ("No pada-final rule (final laghu stays laghu)",
         lambda: setattr(evaluate, "matches", matches_no_final_rule)),
        ("No conjuncts across word boundaries",
         lambda: setattr(evaluate, "scan", scan_word_by_word)),
    ]
    for name, apply in settings:
        reset()
        apply()
        per, total = accuracy()
        print(f"{name:<46}{fmt(per, total)}")
        rows.append({"part": "A", "setting": name, "correct": total[0], "verses": total[1],
                     "accuracy": f"{total[0]/total[1]:.3f}"})
    reset()

    print("\nPart B: fuzzy fallback (closest meter by edit distance)")
    h, n = fuzzy_top1()
    print(f"  Closest meter is the true meter: {h}/{n} ({h/n:.1%})")
    rows.append({"part": "B", "setting": "fuzzy top-1, clean text", "correct": h, "verses": n,
                 "accuracy": f"{h/n:.3f}"})

    print("\nPart C: noise (k random typos per verse, 5 runs each, mean)")
    print(f"  {'typos':<8}{'exact':>12}{'fuzzy top-1':>14}")
    for k in [0, 1, 2, 3]:
        ex, fz = [], []
        for seed in range(5):
            rng = random.Random(seed * 100 + k)
            noisy = [dict(v, verse=corrupt(v["verse"], k, rng)) for v in VERSES]
            ex.append(accuracy(noisy)[1][0])
            fz.append(fuzzy_top1(noisy)[0])
        e, f = sum(ex) / len(ex) / len(VERSES), sum(fz) / len(fz) / len(VERSES)
        print(f"  {k:<8}{e:>12.1%}{f:>14.1%}")
        rows.append({"part": "C", "setting": f"{k} typos per verse (exact)", "correct": "",
                     "verses": len(VERSES), "accuracy": f"{e:.3f}"})
        rows.append({"part": "C", "setting": f"{k} typos per verse (fuzzy top-1)", "correct": "",
                     "verses": len(VERSES), "accuracy": f"{f:.3f}"})

    with open("ablation_results.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("\nSaved ablation_results.csv")


if __name__ == "__main__":
    main()
