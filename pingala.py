"""Step 2: Pingala's procedures for meters (G = guru, L = laghu).

prastara(n)  : list ALL 2**n patterns of n syllables, in the traditional order
sankhya(n)   : how many patterns there are (2**n)
nasta(n, r)  : "lost" pattern -> give the pattern in row r (1-based) of the prastara
uddista(p)   : "pointed-out" pattern -> give its row number in the prastara
matra_patterns(m) : all patterns whose total length is m matras (L = 1, G = 2)

Traditional order (n = 3): GGG, LGG, GLG, LLG, GGL, LGL, GLL, LLL
(the first column alternates G, L, G, L ... and the last row is all laghu).
"""
from itertools import product
from math import comb


def sankhya(n):
    return 2 ** n


def prastara(n):
    rows = []
    for bits in product("GL", repeat=n):          # last syllable changes slowest
        rows.append("".join(reversed(bits)))
    return rows


def nasta(n, row):
    """Pingala's halving rule: odd row -> write G, add one, halve; even row -> write L, halve."""
    if not 1 <= row <= 2 ** n:
        raise ValueError("row must be between 1 and 2**n")
    out = []
    for _ in range(n):
        if row % 2 == 1:
            out.append("G")
            row = (row + 1) // 2
        else:
            out.append("L")
            row = row // 2
    return "".join(out)


def uddista(pattern):
    """Row number (1-based): 1 + sum of 2**j for every L at position j (counting from the left, from 0)."""
    return 1 + sum(2 ** j for j, ch in enumerate(pattern) if ch == "L")


def matra_patterns(m):
    """All laghu/guru patterns that add up to m matras (L = 1, G = 2)."""
    if m == 0:
        return [""]
    if m < 0:
        return []
    return ["L" + p for p in matra_patterns(m - 1)] + ["G" + p for p in matra_patterns(m - 2)]


def fibonacci(k):
    a, b = 1, 1
    for _ in range(k - 1):
        a, b = b, a + b
    return a


def patterns_with_k_gurus(n, k):
    """Meru-prastara: number of n-syllable patterns with exactly k gurus = C(n, k)."""
    return comb(n, k)


if __name__ == "__main__":
    print("prastara(3):", prastara(3))
    print("sankhya(3):", sankhya(3))
    print("nasta(3, 6):", nasta(3, 6), " (expected LGL)")
    print("uddista('LGL'):", uddista("LGL"), " (expected 6)")

    # self-checks: nasta and uddista must undo each other, and prastara must follow the same order
    for n in range(1, 11):
        rows = prastara(n)
        assert len(rows) == sankhya(n)
        for r, p in enumerate(rows, start=1):
            assert nasta(n, r) == p, (n, r, p)
            assert uddista(p) == r, (n, r, p)
    print("nasta/uddista/prastara agree for n = 1..10")

    # Fibonacci check: patterns of total length m matras
    for m in range(1, 13):
        assert len(matra_patterns(m)) == fibonacci(m + 1), m
    print("matra patterns:", [len(matra_patterns(m)) for m in range(1, 9)], "-> Fibonacci numbers")

    # Meru-prastara row for n = 4 (patterns with k gurus)
    print("n=4, k=0..4:", [patterns_with_k_gurus(4, k) for k in range(5)])
