#!/usr/bin/env python3
"""How far off is a float64 FFT scorer on the two best posted certificates? (data only)

    python3 -I float_score_check.py <dir with the cloned repositories> replay_results.json

Scores jsamar/erdos-min-overlap-record's 75,264- and 150,528-step height lists with
scipy.signal.fftconvolve in float64 and subtracts the exact scores recorded in
replay_results.json (computed by verify_overlap.py).  Needs numpy and scipy.
"""
import json
import os
import sys
from fractions import Fraction

import numpy as np
from scipy.signal import fftconvolve


def main(root, replay_file):
    exact = {r["file"]: Fraction(r["bound_exact"]) for r in json.load(open(replay_file))}
    rows = []
    for rel in ("c1b_75264/construction.json", "c1b_150528/construction.json"):
        d = json.load(open(os.path.join(root, "jsamar_erdos-min-overlap-record", rel)))
        h = np.array(d["values"], dtype=np.float64) / d["denominator"]
        n = len(h)
        score = float(fftconvolve(1.0 - h, h[::-1], mode="full").max() * 2.0 / n)
        rows.append({"file": rel, "n": n, "float64_fft_score": repr(score),
                     "float_minus_exact": float(Fraction(score) - exact[rel]),
                     "float_mass_test_passes": bool(h.sum() == n / 2)})
    gap = exact["c1b_75264/construction.json"] - exact["c1b_150528/construction.json"]
    print(json.dumps({"rows": rows, "exact_gap_between_the_two": float(gap),
                      "float64_spacing_near_0.38": float(np.spacing(0.38))}, indent=2))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
