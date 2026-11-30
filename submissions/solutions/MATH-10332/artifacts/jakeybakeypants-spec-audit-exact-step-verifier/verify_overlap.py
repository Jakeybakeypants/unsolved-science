#!/usr/bin/env python3
"""Exact verifier for step-function upper bounds on the Erdos minimum overlap constant.

Catalog problem: MATH-10332 (Unsolved Science).  Standard library only; no floating
point is used anywhere in the decision path.

THE PROBLEM
-----------
Discrete form (Erdos 1955).  Split {1, ..., 2n} into two sets A, B with n elements
each.  For an integer k let M_k = #{(a, b) in A x B : a - b = k}, and let
M(n) = min over all such splits of max_k M_k.  The question is the value of
C = lim M(n)/n.

Continuous form.  This verifier uses the formulation printed for the constant
C_1b in the teorth/optimizationproblems table (constants/1b.md) and in the
AlphaEvolve paper (problem B.5), shifted from [-1, 1] to [0, 2]:

    f : [0, 2] -> [0, 1] measurable,   integral of f = 1,
    g = 1 - f on [0, 2],   f = g = 0 outside [0, 2],
    M(f) = sup over real x of  integral f(t) g(t + x) dt,
    C = inf over all such f of M(f).

That the continuous infimum equals lim M(n)/n is a theorem (attributed to
Swinnerton-Dyer in Haugland's papers, J. Number Theory 58 (1996) and
arXiv:1609.08000).  It is NOT re-proved here.  What this file proves by computation
is the inequality  M(h) = (printed rational)  for one explicit step function h, and
therefore  C <= (printed rational)  given that theorem.

WHY CHECKING GRID SHIFTS IS ENOUGH (the only analytic step)
----------------------------------------------------------
Let h take the value h_i on the cell I_i = [i w, (i+1) w), i = 0..N-1, w = 2/N.
Then f = sum_i h_i 1_{I_i} and g = sum_l (1 - h_l) 1_{I_l}, so for every real x

    F(x) := integral f(t) g(t + x) dt
          = sum_{i,l} h_i (1 - h_l) |I_i intersect (I_l - x)|
          = w * sum_{i,l} h_i (1 - h_l) * T(l - i - x/w),     T(u) = max(0, 1 - |u|).

Each term T(l - i - x/w) is continuous in x and affine on every interval
[j w, (j+1) w] with j an integer, because the kinks of T sit at integers.  A finite
sum of such terms with fixed coefficients is again continuous and affine on each
of those intervals, so on each of them F is largest at an end point.  For
|x| >= 2 every term is 0.  Hence

    sup_x F(x) = max over integers j with |j| <= N-1 of F(j w),
    F(j w) = (2/N) * sum_{i : 0 <= i, i+j <= N-1} h_i (1 - h_{i+j}).

Both signs of j are needed: F(-x) is the same expression with f and g swapped,
which is a different number in general.

EXACT ARITHMETIC
----------------
Heights are given as integers a_i over one common denominator D (h_i = a_i / D).
Checked exactly: every a_i is a JSON integer with 0 <= a_i <= D, and
2 * sum(a_i) == N * D (total mass exactly 1).  With b_i = D - a_i,

    S_j = sum_i a_i * b_{i+j}        (an integer),
    bound = 2 * max_j S_j / (N * D^2) (a fractions.Fraction).

Two independent ways of getting every S_j are implemented:
  * direct:    the double loop above, term by term, in fractions.Fraction;
  * kronecker: one big-integer product (the a_i and the reversed b_i packed in
               base 2^B, with 2^B > N * D^2 so no digit can carry).
For N <= --direct-limit (default 3000) both run and must agree on every shift.
Above that only the Kronecker product runs for all shifts, and the deciding shift
plus a spread of other shifts are summed again term by term.

FILE FORMAT (JSON)
------------------
    {"n": N, "denominator": D, "numerators": [a_0, ..., a_{N-1}]}
Optional: "claimed_bound": "p/q" (must equal the computed bound exactly) and
"claimed_bound_decimal_upper" (the computed bound must be <= it).  Numbers written
with a decimal point or exponent are rejected, so a certificate cannot smuggle in
rounding.  For replaying other people's files, {"values": ["p/q", ...]} (heights as
fraction strings) is also accepted.

USAGE
-----
    python3 verify_overlap.py certificate.json            # verify, print the bound
    python3 verify_overlap.py certificate.json --below 380924/1000000
    python3 verify_overlap.py --selftest                  # hand cases + rejections
Exit status 0 means every check passed (and, with --below, bound < threshold).
"""
import argparse
import hashlib
import json
import sys
from fractions import Fraction
from math import gcd


class Reject(Exception):
    pass


def _no_float(text):
    raise Reject("certificate contains a non-integer number literal %r; only integers and "
                 "'p/q' strings are allowed" % (text,))


def load_certificate(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    sha = hashlib.sha256(raw).hexdigest()
    try:
        data = json.loads(raw.decode("utf-8"), parse_float=_no_float, parse_constant=_no_float)
    except ValueError as exc:
        raise Reject("not valid JSON: %s" % exc)
    if not isinstance(data, dict):
        raise Reject("top level must be a JSON object")
    return data, sha


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def heights_from(data):
    """Return (N, D, [a_i]) with h_i = a_i / D, after the exact admissibility checks."""
    if "numerators" in data:
        num, den = data["numerators"], data.get("denominator")
        if not _is_int(den) or den <= 0:
            raise Reject("'denominator' must be a positive integer")
        if not isinstance(num, list) or not num:
            raise Reject("'numerators' must be a non-empty list")
        for i, a in enumerate(num):
            if not _is_int(a):
                raise Reject("numerator %d is not an integer" % i)
        a_list = list(num)
    elif "values" in data:
        vals = data["values"]
        if not isinstance(vals, list) or not vals:
            raise Reject("'values' must be a non-empty list")
        fr = []
        for i, v in enumerate(vals):
            if _is_int(v):
                fr.append(Fraction(v))
            elif isinstance(v, str):
                p, sep, q = v.partition("/")
                try:
                    pi, qi = int(p), (int(q) if sep else 1)
                except ValueError:
                    raise Reject("value %d is not 'p/q' with integers: %r" % (i, v))
                if qi <= 0:
                    raise Reject("value %d has a non-positive denominator" % i)
                fr.append(Fraction(pi, qi))
            else:
                raise Reject("value %d must be an integer or a 'p/q' string" % i)
        den = 1
        for x in fr:
            den = den * x.denominator // gcd(den, x.denominator)
        a_list = [x.numerator * (den // x.denominator) for x in fr]
    else:
        raise Reject("need 'numerators' + 'denominator', or 'values'")
    n = len(a_list)
    if "n" in data and data["n"] != n:
        raise Reject("'n' is %r but %d heights were given" % (data["n"], n))
    for i, a in enumerate(a_list):
        if a < 0 or a > den:
            raise Reject("height %d = %d/%d is outside [0, 1]" % (i, a, den))
    if 2 * sum(a_list) != n * den:
        raise Reject("total mass is %s, not exactly 1" % (Fraction(2 * sum(a_list), n * den),))
    return n, den, a_list


def shift_sum_direct(a, den, j, hf=None, gf=None):
    """S_j / D^2 = sum_i h_i (1 - h_{i+j}), term by term in Fractions."""
    n = len(a)
    if hf is None:
        hf = [Fraction(x, den) for x in a]
        gf = [1 - x for x in hf]
    total = Fraction(0)
    for i in range(max(0, -j), min(n, n - j)):
        total += hf[i] * gf[i + j]
    return total


def all_shift_sums_direct(a, den):
    n = len(a)
    hf = [Fraction(x, den) for x in a]
    gf = [1 - x for x in hf]
    return {j: shift_sum_direct(a, den, j, hf, gf) for j in range(-(n - 1), n)}


def all_shift_sums_kronecker(a, den):
    """All S_j = sum_i a_i (D - a_{i+j}) from one big-integer product (exact integers)."""
    n = len(a)
    b = [den - x for x in a]
    nbytes = ((n * den * den).bit_length() + 8) // 8          # 2^(8*nbytes) > n * D^2 >= any S_j
    big_a = int.from_bytes(b"".join(x.to_bytes(nbytes, "little") for x in a), "little")
    big_b = int.from_bytes(b"".join(x.to_bytes(nbytes, "little") for x in reversed(b)), "little")
    prod = (big_a * big_b).to_bytes(nbytes * (2 * n), "little")
    # coefficient k of A(x) * Brev(x) is sum over i + (n-1-l) = k of a_i b_l, i.e. S_j with j = n-1-k
    out = {}
    for k in range(2 * n - 1):
        out[n - 1 - k] = int.from_bytes(prod[k * nbytes:(k + 1) * nbytes], "little")
    if any(prod[(2 * n - 1) * nbytes:]):
        raise Reject("internal error: Kronecker product overflowed its digits")
    return out


def decimal_bracket(fr, digits=25):
    """(floor, ceil) of fr at the given number of decimals, as strings; integers only."""
    scale = 10 ** digits
    lo = fr.numerator * scale // fr.denominator
    hi = lo if lo * fr.denominator == fr.numerator * scale else lo + 1

    def fmt(v):
        s = str(v).rjust(digits + 1, "0")
        return s[:-digits] + "." + s[-digits:]
    return fmt(lo), fmt(hi)


def verify(data, direct_limit=3000, spot_checks=64):
    n, den, a = heights_from(data)
    kron = all_shift_sums_kronecker(a, den)
    d2 = den * den
    if n <= direct_limit:
        direct = all_shift_sums_direct(a, den)
        for j, val in direct.items():
            if val != Fraction(kron[j], d2):
                raise Reject("internal disagreement between direct and Kronecker sums at shift %d" % j)
        method = "direct Fraction double loop over all %d shifts, and Kronecker product; they agree" % (2 * n - 1)
    else:
        method = "Kronecker product over all %d shifts" % (2 * n - 1)
    smax = max(kron.values())
    argmax = sorted(j for j, v in kron.items() if v == smax)
    if n > direct_limit:
        step = max(1, (2 * n - 1) // spot_checks)
        probe = set(argmax) | set(range(-(n - 1), n, step)) | {0, n - 1, -(n - 1)}
        for j in sorted(probe):
            if shift_sum_direct(a, den, j) != Fraction(kron[j], d2):
                raise Reject("internal disagreement at re-summed shift %d" % j)
        method += "; %d shifts (including every maximizing one) re-summed term by term" % len(probe)
    bound = Fraction(2 * smax, n * d2)
    second = max((v for v in kron.values() if v != smax), default=None)
    result = {
        "n": n,
        "denominator": den,
        "mass": "1",
        "bound": bound,
        "argmax_shifts_in_cells": argmax,
        "argmax_shifts_x": [str(Fraction(2 * j, n)) for j in argmax],
        "shifts_within_1e-9_of_max": sum(1 for v in kron.values() if Fraction(2 * (smax - v), n * d2) < Fraction(1, 10 ** 9)),
        "runner_up_gap": None if second is None else Fraction(2 * (smax - second), n * d2),
        "method": method,
    }
    if "claimed_bound" in data:
        claim = data["claimed_bound"]
        if not isinstance(claim, str):
            raise Reject("'claimed_bound' must be a 'p/q' string")
        p, _, q = claim.partition("/")
        try:
            claimed = Fraction(int(p), int(q or 1))
        except (ValueError, ZeroDivisionError):
            raise Reject("'claimed_bound' is not 'p/q' with integers: %r" % (claim,))
        if claimed != bound:
            raise Reject("claimed_bound %s differs from the computed bound %s" % (claim, bound))
        result["claimed_bound_matches"] = True
    if "claimed_bound_decimal_upper" in data:
        claim = data["claimed_bound_decimal_upper"]
        if not isinstance(claim, str):
            raise Reject("'claimed_bound_decimal_upper' must be a decimal string")
        whole, _, frac = claim.partition(".")
        if not (whole + frac).isdigit():
            raise Reject("'claimed_bound_decimal_upper' is not a plain decimal: %r" % (claim,))
        if not (bound <= Fraction(int(whole + frac), 10 ** len(frac))):
            raise Reject("computed bound exceeds claimed_bound_decimal_upper %s" % claim)
        result["claimed_decimal_upper_holds"] = True
    return result


def selftest():
    ok = True

    def expect(name, data, want):
        nonlocal ok
        try:
            got = verify(data)["bound"]
            good = (got == want)
        except Reject as exc:
            got, good = "REJECTED (%s)" % exc, (want is None)
        ok = ok and good
        print("  %-58s %s  -> %s" % (name, "ok  " if good else "FAIL", got))

    half = Fraction(1, 2)
    # f = 1/2 on [0,2]: F(0) = 2 * (1/2)(1/2) = 1/2 (Erdos's trivial bound 1/2).
    expect("constant 1/2 on 2 cells gives 1/2", {"denominator": 2, "numerators": [1, 1]}, half)
    expect("constant 1/2 on 7 cells gives 1/2", {"denominator": 2, "numerators": [1] * 7}, half)
    # f = 1 on [0,1], 0 on [1,2]: g = 1 on [1,2]; F(1) = 1.
    expect("indicator of [0,1] gives 1", {"denominator": 1, "numerators": [1, 0]}, Fraction(1))
    # f = 1 on [1,2]: only negative shifts see any overlap, F(-1) = 1 (both signs matter).
    expect("indicator of [1,2] gives 1 (negative shift)", {"denominator": 1, "numerators": [0, 1]}, Fraction(1))
    # f = 1 on [1/2,3/2]: g = 1 on [0,1/2] and [3/2,2]; F(1) = F(-1) = 1/2.
    expect("indicator of [1/2,3/2] gives 1/2", {"denominator": 1, "numerators": [0, 1, 1, 0]}, half)
    # h = (1, 1/2, 1/2, 0), so 1 - h = (0, 1/2, 1/2, 1) and w = 1/2.
    # S_0 = 0 + 1/4 + 1/4 + 0 = 1/2, S_1 = 1/2 + 1/4 + 1/2 = 5/4, S_2 = 1/2 + 1/2 = 1, S_3 = 1,
    # S_-1 = 0 + 1/4 + 0 = 1/4, S_-2 = 0, S_-3 = 0.  Bound = (2/4) * (5/4) = 5/8.
    five8 = Fraction(5, 8)
    expect("(1, 1/2, 1/2, 0) by hand gives 5/8", {"denominator": 2, "numerators": [2, 1, 1, 0]}, five8)
    expect("same heights as 'p/q' strings", {"values": ["1/1", "1/2", "2/4", "0/3"]}, five8)
    # Refining the grid does not change the function, so the bound must not move.
    base = [3, 0, 5, 7, 2, 7, 1, 3]                              # sum 28 = 8 * 7 / 2
    b1 = verify({"denominator": 7, "numerators": base})["bound"]
    expect("3x refinement leaves the bound unchanged", {"denominator": 7, "numerators": [x for x in base for _ in range(3)]}, b1)
    # Rejections.
    expect("reject: mass 1 + 1/8", {"denominator": 2, "numerators": [1, 1, 1, 2]}, None)
    expect("reject: height above 1", {"denominator": 2, "numerators": [3, 1, 0, 0]}, None)
    expect("reject: negative height", {"denominator": 2, "numerators": [-1, 2, 2, 1]}, None)
    expect("reject: wrong 'n'", {"n": 3, "denominator": 2, "numerators": [1, 1]}, None)
    expect("reject: wrong claimed_bound", {"denominator": 2, "numerators": [1, 1], "claimed_bound": "49/100"}, None)
    expect("reject: bound above claimed decimal", {"denominator": 2, "numerators": [1, 1], "claimed_bound_decimal_upper": "0.4999"}, None)
    try:
        json.loads('{"denominator": 2, "numerators": [1.0, 1]}', parse_float=_no_float)
        good = False
    except Reject:
        good = True
    ok = ok and good
    print("  %-58s %s" % ("reject: a float literal in the file", "ok  " if good else "FAIL"))
    # direct and Kronecker paths agree on a pseudo-random instance (fixed LCG, no RNG module);
    # heights come in pairs (v, 1000 - v) over D = 1000, so the mass is exactly 1 by construction.
    x, vals = 12345, []
    for _ in range(40):
        x = (1103515245 * x + 12345) % (2 ** 31)
        v = (x >> 8) % 1001
        vals += [v, 1000 - v]
    _, d0, a0 = heights_from({"denominator": 1000, "numerators": vals})
    good = all(Fraction(v, d0 * d0) == shift_sum_direct(a0, d0, j) for j, v in all_shift_sums_kronecker(a0, d0).items())
    ok = ok and good
    print("  %-58s %s" % ("direct == Kronecker on a pseudo-random instance", "ok  " if good else "FAIL"))
    # Off-grid shifts: integrate f(t) g(t + x) cell pair by cell pair from interval end points
    # (no tent function, no grid assumption) at rational x between grid points, and check that
    # the value is the straight line between the two neighbouring grid values, hence never above
    # the larger of them.
    den, a = 7, [3, 0, 5, 7, 2, 7, 1, 3]
    n = len(a)
    w = Fraction(2, n)
    hf = [Fraction(v, den) for v in a]

    def overlap_at(x):
        total = Fraction(0)
        for i in range(n):
            for l in range(n):
                lo = max(i * w, l * w - x)
                hi = min((i + 1) * w, (l + 1) * w - x)
                if hi > lo:
                    total += hf[i] * (1 - hf[l]) * (hi - lo)
        return total

    good = True
    for j in range(-n, n):
        left, right = overlap_at(j * w), overlap_at((j + 1) * w)
        if -(n - 1) <= j <= n - 1:
            good = good and left == w * shift_sum_direct(a, den, j)
        for theta in (Fraction(1, 3), Fraction(1, 2), Fraction(17, 19)):
            good = good and overlap_at((j + theta) * w) == (1 - theta) * left + theta * right
    ok = ok and good
    print("  %-58s %s" % ("off-grid shifts lie on the chord between grid shifts", "ok  " if good else "FAIL"))
    print("selftest:", "PASS" if ok else "FAIL")
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(description="Exact verifier for Erdos minimum overlap step-function upper bounds.")
    ap.add_argument("certificate", nargs="?")
    ap.add_argument("--below", help="rational p/q: also require bound < p/q (strict)")
    ap.add_argument("--direct-limit", type=int, default=3000)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args(argv)
    if args.selftest:
        return 0 if selftest() else 1
    if not args.certificate:
        ap.error("give a certificate file or --selftest")
    try:
        data, sha = load_certificate(args.certificate)
        res = verify(data, direct_limit=args.direct_limit)
    except Reject as exc:
        print("REJECTED: %s" % exc)
        return 1
    bound = res["bound"]
    lo, hi = decimal_bracket(bound)
    out = {
        "certificate_sha256": sha,
        "n": res["n"],
        "denominator": res["denominator"],
        "mass": res["mass"],
        "bound_exact": "%d/%d" % (bound.numerator, bound.denominator),
        "bound_decimal_floor_25": lo,
        "bound_decimal_ceil_25": hi,
        "argmax_shifts_in_cells": res["argmax_shifts_in_cells"],
        "argmax_shifts_x": res["argmax_shifts_x"],
        "shifts_within_1e-9_of_max": res["shifts_within_1e-9_of_max"],
        "method": res["method"],
    }
    for key in ("claimed_bound_matches", "claimed_decimal_upper_holds"):
        if key in res:
            out[key] = res[key]
    status = 0
    if args.below:
        p, _, q = args.below.partition("/")
        thr = Fraction(int(p), int(q or 1))
        out["below_threshold"] = {"threshold": str(thr), "strictly_below": bound < thr}
        status = 0 if bound < thr else 1
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print("VERIFIED: admissible step function (0 <= h <= 1, mass exactly 1)")
        for k, v in out.items():
            print("  %s: %s" % (k, v))
    return status


if __name__ == "__main__":
    sys.exit(main())
