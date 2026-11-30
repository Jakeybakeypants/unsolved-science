#!/usr/bin/env python3
"""Exact check that the Sylvester Hadamard discrepancy conjecture of arXiv:2504.20539 fails.

Conjecture (Randomstrasse101, Open Problems of 2024, "Hadamard matrices"):
    for odd k, disc(H_k) = sqrt(2) * sqrt(2^k),
where H_k is the 2^k x 2^k Sylvester Hadamard matrix and
disc(A) = min over x in {+1,-1}^n of ||A x||_inf.

This script uses only the Python standard library and integer arithmetic. It
  1. builds H_9 row by row from H[a][b] = (-1)^popcount(a & b), checks that this agrees with the
     recursive block definition, and multiplies it by each witness directly (no fast transform);
  2. repeats the product with an in-place fast Walsh-Hadamard transform and checks both agree;
  3. checks ||H_9 x||_inf = 28 and 28^2 < 2 * 2^9 (that is, 28 < sqrt(2)*sqrt(512) = 32);
  4. checks the extension x_k = y (x) ... (x) y (x) x_9, y = (1,1,1,-1), for odd k = 11..17:
     ||H_k x_k||_inf = 28 * 2^((k-9)/2), and its square is below 2 * 2^k;
  5. as a sanity check of the definitions, finds disc(H_k) for k = 1, 2, 3, 4 by exhaustive search
     (the conjecture holds at k = 1, 3).

Run:  python3 verify.py      (from this folder; writes results.json; about 10 s on one core)
Exit code 0 only if every check passes.
"""
import json
import pathlib
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent


def sylvester_recursive(k):
    """H_k as a list of rows, from the block definition in the source."""
    rows = [[1]]
    for _ in range(k):
        rows = [r + r for r in rows] + [r + [-v for v in r] for r in rows]
    return rows


def sylvester_entry(a, b):
    return -1 if bin(a & b).count("1") & 1 else 1


def fwht(vec):
    """Returns H_k vec for len(vec) = 2^k, by the fast Walsh-Hadamard transform (integers only)."""
    w = list(vec)
    n = len(w)
    h = 1
    while h < n:
        for i in range(0, n, 2 * h):
            for j in range(i, i + h):
                a, b = w[j], w[j + h]
                w[j], w[j + h] = a + b, a - b
        h *= 2
    return w


def kron(u, v):
    return [a * b for a in u for b in v]


def signs_from_hex(hexs):
    n = 4 * len(hexs)
    bits = bin(int(hexs, 16))[2:].zfill(n)
    return [1 - 2 * int(c) for c in bits]


def main():
    ok = True
    out = {"checks": {}, "witnesses": {}, "extension": {}, "small_k_exhaustive": {}}

    def check(name, cond):
        nonlocal ok
        out["checks"][name] = bool(cond)
        if not cond:
            ok = False
            print("FAIL:", name)

    wit = json.loads((HERE / "witness.json").read_text())

    # H_9 two ways.
    k = 9
    n = 1 << k
    H = sylvester_recursive(k)
    check("H_9 recursive definition equals (-1)^popcount(a&b)",
          all(H[a][b] == sylvester_entry(a, b) for a in range(n) for b in range(n)))
    check("H_9 rows are pairwise orthogonal (spot check: H H^T diagonal and first row)",
          all(sum(v * v for v in H[a]) == n for a in range(n))
          and all(sum(p * q for p, q in zip(H[0], H[a])) == 0 for a in range(1, n)))

    first = None
    for name, hexs in wit["truth_tables_hex"].items():
        x = signs_from_hex(hexs)
        check(f"{name}: length 512 and entries +-1", len(x) == n and all(v in (1, -1) for v in x))
        direct = [sum(p * q for p, q in zip(row, x)) for row in H]
        fast = fwht(x)
        check(f"{name}: direct product equals fast transform", direct == fast)
        m = max(abs(v) for v in direct)
        spectrum = {str(a): c for a, c in sorted(Counter(abs(v) for v in direct).items())}
        check(f"{name}: Parseval sum of squares = 512^2", sum(v * v for v in direct) == n * n)
        check(f"{name}: max |H_9 x| = 28", m == 28)
        check(f"{name}: 28^2 < 2*2^9", m * m < 2 * n)
        out["witnesses"][name] = {
            "max_abs_H9x": m,
            "conjectured_value": 32,
            "abs_value_counts": spectrum,
            "number_of_minus_ones": x.count(-1),
            "nonlinearity_of_boolean_function": (n - m) // 2,
        }
        print(f"{name}: max|Walsh| = {m}  (conjectured disc 32)  |values| counts {spectrum}")
        if first is None:
            first = x

    # Extension to odd k = 9 + 2m.
    y = [1, 1, 1, -1]
    check("H_2 y = 2 y", fwht(y) == [2 * v for v in y])
    xk = first
    for kk in range(11, 18, 2):
        xk = kron(y, xk)
        nn = 1 << kk
        m = max(abs(v) for v in fwht(xk))
        expect = 28 * (1 << ((kk - 9) // 2))
        check(f"k={kk}: max |H_k x_k| = 28*2^((k-9)/2) = {expect}", len(xk) == nn and m == expect)
        check(f"k={kk}: max^2 < 2*2^k", m * m < 2 * nn)
        out["extension"][str(kk)] = {
            "max_abs_Hkx": m,
            "conjectured_value_squared": 2 * nn,
            "max_squared": m * m,
            "ratio_squared_exact": "49/64",
        }
        check(f"k={kk}: max^2 * 64 = 49 * 2 * 2^k", m * m * 64 == 49 * 2 * nn)
        print(f"k={kk}: max|H_k x_k| = {m}, squared {m*m} < {2*nn}")

    # Exhaustive small cases.
    for kk in range(1, 5):
        nn = 1 << kk
        best = None
        for code in range(1 << (nn - 1)):  # x and -x give the same norm: fix x_0 = +1
            x = [1 - 2 * ((code >> (i - 1)) & 1) if i else 1 for i in range(nn)]
            m = max(abs(v) for v in fwht(x))
            if best is None or m < best:
                best = m
        out["small_k_exhaustive"][str(kk)] = {"disc": best, "disc_squared": best * best, "2^k": nn}
        print(f"k={kk}: disc(H_k) = {best} (exhaustive)")
    sm = out["small_k_exhaustive"]
    check("disc(H_1)^2 = 2*2 and disc(H_3)^2 = 2*8 (conjecture holds at k = 1, 3)",
          sm["1"]["disc_squared"] == 4 and sm["3"]["disc_squared"] == 16)
    check("disc(H_2)^2 = 4 and disc(H_4)^2 = 16 (even case)",
          sm["2"]["disc_squared"] == 4 and sm["4"]["disc_squared"] == 16)

    out["all_checks_pass"] = ok
    (HERE / "results.json").write_text(json.dumps(out, indent=2) + "\n")
    print("ALL CHECKS PASS" if ok else "SOME CHECK FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
