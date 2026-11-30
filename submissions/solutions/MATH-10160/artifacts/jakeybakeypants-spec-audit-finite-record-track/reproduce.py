#!/usr/bin/env python3
"""Re-derive every number quoted in the MATH-10160 spec audit, exactly.

  python3 reproduce.py            # verify, compare, rewrite results.json

Standard library only (the search programs are NOT run here; they need numpy,
scipy and numba and are stochastic in wall-clock mode).  Exit status 0 iff
  * the verifier's self-tests pass (known exact values; invalid inputs rejected),
  * every configuration in configurations/ and baselines/ is valid, and
  * every baseline reproduces the exact fraction stated by its source.
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heilbronn_verify as hv

# The Heilbronn tracker's minimal polynomial for the triangle n = 11 value
# (math.tejstead.com/heilbronn/triangle/11, data/canonical/triangle/n11.json).
T11_POLY = [1011466570038909840, -61466944226230595232, 907432336598652742572, 6949815954004975270119,
            -172988796750685677368738, -440725435064635936977209, 8189217351544212941245001,
            19409148088019531147406410, -62591326820175894704348590, -73728098063632444097933977,
            163485900461635219362256358, 8630833231832902477977498, 96907959773628435631853994,
            29882099349975917905402053, 9150784972225868037074965, 5390497410699904416698271,
            386726293821797392786129]  # coefficients of x^0 .. x^16


def poly(c, x):
    r = F(0)
    for a in reversed(c):
        r = r * x + a
    return r


def val(variant, pts):
    return hv.verify(variant, [(F(a), F(b)) for a, b in pts])[1]


def rejected(variant, pts):
    try:
        hv.verify(variant, [(hv.parse_number(a), hv.parse_number(b)) for a, b in pts])
    except hv.Invalid:
        return True
    return False


def self_tests():
    t = {}
    t["triangle n=3 vertices -> 1"] = val("triangle", [("0", "0"), ("1", "0"), ("0", "1")]) == 1
    t["triangle n=4 vertices+centroid -> 1/3"] = val("triangle", [("0", "0"), ("1", "0"), ("0", "1"), ("1/3", "1/3")]) == F(1, 3)
    t["square n=4 corners -> 1/2"] = val("square", [("0", "0"), ("1", "0"), ("1", "1"), ("0", "1")]) == F(1, 2)
    t["convex n=4 parallelogram -> 1/2"] = val("convex", [("0", "0"), ("3", "1"), ("4", "5"), ("1", "4")]) == F(1, 2)
    t["convex n=6 affine-regular hexagon -> 1/6"] = val("convex", [("1", "0"), ("1", "1"), ("0", "1"), ("-1", "0"), ("-1", "-1"), ("0", "-1")]) == F(1, 6)
    # affine invariance of the convex value (map (x,y) -> (2x+y+7, x-3y))
    hexa = [(1, 0), (1, 1), (0, 1), (-1, 0), (-1, -1), (0, -1)]
    t["convex value is affine invariant"] = val("convex", [(str(2 * x + y + 7), str(x - 3 * y)) for x, y in hexa]) == F(1, 6)
    t["reject: point outside triangle"] = rejected("triangle", [("0", "0"), ("1", "0"), ("0", "1"), ("0.6", "0.5")])
    t["reject: point outside square"] = rejected("square", [("0", "0"), ("1", "0"), ("0", "1"), ("1.0000000001", "0.5")])
    t["reject: collinear triple (value 0)"] = rejected("square", [("0", "0"), ("0.5", "0.5"), ("1", "1"), ("0", "1")])
    t["reject: repeated point"] = rejected("convex", [("0", "0"), ("1", "0"), ("0", "1"), ("0", "1")])
    t["reject: float / exponent literal"] = rejected("square", [("0", "0"), ("1", "0"), ("1e-1", "1")])
    # the two hull-area computations on 2000 small-grid rational point sets (many collinear cases)
    import random
    rng = random.Random(10160)
    agree = True
    for _ in range(2000):
        g = rng.choice([3, 4, 6, 10, 50])
        pts = list({(F(rng.randint(0, g), rng.choice([1, 2, 3, 7])), F(rng.randint(0, g), rng.choice([1, 5, 9]))) for _ in range(rng.randint(3, 9))})
        if len(pts) < 3:
            continue
        D, ip = hv.to_integers(pts)
        b2 = F(hv.hull_giftwrap_area2(ip), D * D)
        try:
            a2, _ = hv.region_area2_A("convex", pts)
        except hv.Invalid:
            a2 = F(0)
        agree = agree and (a2 == b2)
    t["hull area: monotone chain == gift wrapping on 2000 random rational sets"] = agree
    try:
        hv.parse_number(0.5)
        t["reject: JSON number instead of string"] = False
    except hv.Invalid:
        t["reject: JSON number instead of string"] = True
    return t


def check_file(path):
    variant, pts = hv.load(path)
    out, v = hv.verify(variant, pts)
    return out, v


def rel(a, b):
    """(a - b) / b as a short decimal string (display only; the sign is exact)."""
    d = (a - b) / b
    return ("%+.3e" % float(d)) if d != 0 else "0"


def main():
    res = {"verifier_self_tests": self_tests(), "baselines": {}, "configurations": {}, "comparisons": []}
    ok = all(res["verifier_self_tests"].values())
    base = {}
    for name in sorted(os.listdir(os.path.join(HERE, "baselines"))):
        if not name.endswith(".json"):
            continue
        p = os.path.join(HERE, "baselines", name)
        meta = json.load(open(p))
        out, v = check_file(p)
        stated = F(meta["tracker_value_fraction"])
        out["matches_fraction_stated_by_tracker"] = (v == stated)
        out["credit_on_tracker"] = meta.get("tracker_credit")
        ok = ok and v == stated
        res["baselines"][name] = out
        base[(out["variant"], out["n"])] = (name, v)
    for name in sorted(os.listdir(os.path.join(HERE, "configurations"))):
        if not name.endswith(".json"):
            continue
        p = os.path.join(HERE, "configurations", name)
        out, v = check_file(p)
        meta = json.load(open(p))
        out["search"] = meta.get("search") or meta.get("refinement")
        res["configurations"][name] = out
        key = (out["variant"], out["n"])
        if key in base:
            bname, bv = base[key]
            res["comparisons"].append({
                "configuration": name, "baseline": bname,
                "ours_minus_baseline_sign": (v > bv) - (v < bv),
                "relative_difference": rel(v, bv),
                "beats_baseline_by_more_than_1e-9_relative": v * 10 ** 9 > bv * (10 ** 9 + 1),
                "within_1e-9_relative_of_baseline": abs(v - bv) * 10 ** 9 <= bv,
            })
    # triangle n = 11: bracket a root of the tracker's degree-16 polynomial
    p = os.path.join(HERE, "configurations", "triangle_n11_refined_40digits.json")
    if os.path.exists(p):
        _, v = check_file(p)
        e = F(1, 10 ** 37)
        lo, hi = poly(T11_POLY, v - e), poly(T11_POLY, v + e)
        res["triangle_n11_minimal_polynomial_check"] = {
            "statement": "the tracker's degree-16 polynomial changes sign on [v - 1e-37, v + 1e-37], v = exact value of triangle_n11_refined_40digits.json",
            "sign_change": (lo > 0) != (hi > 0),
        }
        ok = ok and ((lo > 0) != (hi > 0))
    res["all_checks_passed"] = bool(ok)
    with open(os.path.join(HERE, "results.json"), "w") as fh:
        json.dump(res, fh, indent=1)
        fh.write("\n")
    for c in res["comparisons"]:
        print(c)
    print("self-tests:", "PASS" if all(res["verifier_self_tests"].values()) else "FAIL")
    print("all checks passed:", ok)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
