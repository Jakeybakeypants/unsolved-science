#!/usr/bin/env python3
"""Exact replay of the 95-step function in the AlphaEvolve results notebook (data only).

    python3 -I replay_alphaevolve.py <path to mathematical_results.ipynb>

Reads the number list of section B.5 as text (none of the notebook's code is run), mirrors
it as the notebook does (best[:-1] followed by best reversed), takes every literal as the
float64 it denotes, and computes with fractions.Fraction: the exact sum of the heights
minus n/2, and the exact maximum over all grid shifts.  It shows what a floating-point
acceptance test can and cannot see; it does not turn the list into a certificate.
"""
import json
import sys
from fractions import Fraction


def main(path):
    nb = json.load(open(path, encoding="utf-8"))
    cell = None
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] == "markdown" and "".join(c["source"]).startswith("# B.5."):
            cell = next(x for x in nb["cells"][i + 1:] if "best_sequence = np.array([" in "".join(x["source"]))
            break
    src = "".join(cell["source"])
    body = src[src.index("[") + 1:src.index("]")]
    lit = [x.strip() for x in body.replace("\n", " ").split(",") if x.strip()]
    lit = lit[:-1] + lit[::-1]
    h = [Fraction(float(x)) for x in lit]
    n = len(h)
    excess = sum(h) - Fraction(n, 2)
    best = max(sum(h[i] * (1 - h[i + j]) for i in range(max(0, -j), min(n, n - j))) for j in range(-(n - 1), n))
    val = best * 2 / n
    fsum = 0.0
    for x in lit:
        fsum += float(x)
    try:                                    # the notebook's own acceptance test, if numpy is installed
        import numpy as np
        numpy_test = bool(np.sum(np.array([float(x) for x in lit])) == n / 2.0)
    except ImportError:
        numpy_test = None
    out = {
        "steps": n,
        "notebook_test_np_sum_equals_n_over_2": numpy_test,
        "heights_in_unit_interval": all(0 <= x <= 1 for x in h),
        "float64_left_to_right_sum_equals_n_over_2": fsum == n / 2,
        "exact_sum_minus_n_over_2": "%d/%d" % (excess.numerator, excess.denominator),
        "exact_sum_minus_n_over_2_approx": float(excess),
        "exact_mass_is_1": excess == 0,
        "exact_max_over_grid_shifts_floor_20": "0.%020d" % (val.numerator * 10 ** 20 // val.denominator),
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
