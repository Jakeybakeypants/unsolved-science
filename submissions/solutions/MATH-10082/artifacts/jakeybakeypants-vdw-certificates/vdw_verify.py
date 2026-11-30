#!/usr/bin/env python3
"""Exact certificate verifier for van der Waerden lower bounds.

A certificate is a colouring c of {1, ..., n} with r colours.  The verifier
checks, with integer arithmetic only, that for every colour j there is no
arithmetic progression a, a+d, ..., a+(k_j-1)d (d >= 1) inside {1..n} whose
terms all have colour j.  If the check passes, the certificate proves

        w(r; k_1, ..., k_r) > n          (diagonal case: W(r, k) >= n + 1).

Certificate file (JSON):
    {"r": 2, "k": [3, 39], "n": 1418, "colouring": "1101..."}
"colouring" is a string of length n; character i (1-based) is the colour of
the integer i, written with the alphabet 0-9a-z (colour 0 = '0', ...,
colour 10 = 'a', ...).  Optional key "rle": run-length form
[[colour, run], ...] may be given instead of "colouring".

Two independent methods are implemented:
  * bitset  (default): for colour class S (a Python int used as a bitset) and
    every difference d, S & (S>>d) & ... & (S>>(k-1)d) must be 0.
    Cost O(n/(k-1) * k * n/64) word operations; n = 10^6 is feasible.
  * naive   (--method naive, or --method both): explicit loop over (a, d) with
    early exit, sharing no code with the bitset method.

Exit status 0 = PASS (statement certified), 1 = FAIL, 2 = malformed input.
No floating point, no randomness, no third-party imports.
"""
import argparse
import hashlib
import json
import sys

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"


class Malformed(Exception):
    pass


def load_certificate(path):
    with open(path, "r", encoding="ascii") as fh:
        cert = json.load(fh)
    for key in ("r", "k", "n"):
        if key not in cert:
            raise Malformed("missing key %r" % key)
    r, ks, n = cert["r"], cert["k"], cert["n"]
    if not (isinstance(r, int) and 1 <= r <= len(ALPHABET)):
        raise Malformed("r must be an integer in 1..%d" % len(ALPHABET))
    if isinstance(ks, int):
        ks = [ks] * r
    if not (isinstance(ks, list) and len(ks) == r and all(isinstance(k, int) and k >= 2 for k in ks)):
        raise Malformed("k must be a list of r integers >= 2 (or one integer)")
    if not (isinstance(n, int) and n >= 0):
        raise Malformed("n must be a non-negative integer")
    if "colouring" in cert:
        text = cert["colouring"]
        if not isinstance(text, str):
            raise Malformed("colouring must be a string")
        try:
            colours = [ALPHABET.index(ch) for ch in text]
        except ValueError:
            raise Malformed("colouring contains a character outside 0-9a-z")
    elif "rle" in cert:
        colours = []
        for item in cert["rle"]:
            if not (isinstance(item, list) and len(item) == 2 and all(isinstance(v, int) for v in item) and item[1] >= 1):
                raise Malformed("rle items must be [colour, run>=1]")
            colours.extend([item[0]] * item[1])
    else:
        raise Malformed("missing key 'colouring' (or 'rle')")
    if len(colours) != n:
        raise Malformed("colouring has length %d but n = %d" % (len(colours), n))
    if any(not (0 <= c < r) for c in colours):
        raise Malformed("colouring uses a colour outside 0..r-1")
    return r, ks, n, colours


def find_ap_bitset(colours, colour, k):
    """Return (a, d) of a monochromatic k-term AP in the given colour, or None."""
    n = len(colours)
    mask = 0
    for i, c in enumerate(colours):          # bit i  <->  integer i + 1
        if c == colour:
            mask |= 1 << i
    d = 1
    while (k - 1) * d <= n - 1:
        acc = mask
        for j in range(1, k):
            acc &= mask >> (j * d)
            if not acc:
                break
        if acc:
            a = (acc & -acc).bit_length()    # lowest set bit, converted to 1-based integer
            return (a, d)
        d += 1
    return None


def find_ap_naive(colours, colour, k):
    """Independent re-implementation: explicit loops, early exit."""
    n = len(colours)
    for a in range(1, n + 1):
        if colours[a - 1] != colour:
            continue
        d = 1
        while a + (k - 1) * d <= n:
            j = 1
            while j < k and colours[a + j * d - 1] == colour:
                j += 1
            if j == k:
                return (a, d)
            d += 1
    return None


def verify(r, ks, n, colours, method="bitset"):
    """Return (ok, message)."""
    finders = {"bitset": [find_ap_bitset], "naive": [find_ap_naive],
               "both": [find_ap_bitset, find_ap_naive]}[method]
    for finder in finders:
        for colour in range(r):
            hit = finder(colours, colour, ks[colour])
            if hit is not None:
                a, d = hit
                return False, ("colour %d contains the %d-term progression a=%d, d=%d (%s)"
                               % (colour, ks[colour], a, d, finder.__name__))
    return True, "no colour j contains a k_j-term arithmetic progression"


def statement(r, ks, n):
    if len(set(ks)) == 1:
        return "W(%d,%d) > %d  (W(%d,%d) >= %d)" % (r, ks[0], n, r, ks[0], n + 1)
    return "w(%d; %s) > %d" % (r, ",".join(map(str, ks)), n)


def self_test():
    # W(2,3) = 9: RRBBRRBB is a good colouring of {1..8}; every colouring of {1..9} fails.
    good = [int(ch) for ch in "00110011"]
    assert verify(2, [3, 3], 8, good, "both")[0]
    count = 0
    for bits in range(1 << 9):
        col = [(bits >> i) & 1 for i in range(9)]
        a = verify(2, [3, 3], 9, col, "bitset")[0]
        b = verify(2, [3, 3], 9, col, "naive")[0]
        assert a == b
        count += a
    assert count == 0, "W(2,3) <= 9 must hold"
    # all 2-colourings of {1..8}: both methods agree, and exactly 6 are good (3 up to swapping colours)
    goods = 0
    for bits in range(1 << 8):
        col = [(bits >> i) & 1 for i in range(8)]
        a = verify(2, [3, 3], 8, col, "bitset")[0]
        assert a == verify(2, [3, 3], 8, col, "naive")[0]
        goods += a
    assert goods == 6, goods
    # mixed: w(2;3,4) = 18, exhaustive over {1..17} must find a good colouring, {1..18} none
    def any_good(n, ks):
        for bits in range(1 << n):
            col = [(bits >> i) & 1 for i in range(n)]
            if find_ap_bitset(col, 0, ks[0]) is None and find_ap_bitset(col, 1, ks[1]) is None:
                assert verify(2, ks, n, col, "naive")[0]
                return True
        return False
    assert any_good(17, [3, 4]) and not any_good(18, [3, 4])
    # an injected progression must be reported with correct (a, d)
    col = [0] * 40
    for x in (5, 12, 19, 26):
        col[x - 1] = 1
    assert find_ap_bitset(col, 1, 4) == (5, 7) and find_ap_naive(col, 1, 4) == (5, 7)
    assert find_ap_bitset(col, 1, 5) is None and find_ap_naive(col, 1, 5) is None
    print("self-test PASS")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("certificate", nargs="*", help="certificate JSON file(s)")
    ap.add_argument("--method", choices=["bitset", "naive", "both"], default="bitset")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        self_test()
    if not args.certificate and not args.self_test:
        ap.error("no certificate given")
    status = 0
    for path in args.certificate:
        try:
            r, ks, n, colours = load_certificate(path)
        except (Malformed, ValueError, OSError) as exc:
            print("MALFORMED %s: %s" % (path, exc))
            status = max(status, 2)
            continue
        ok, msg = verify(r, ks, n, colours, args.method)
        digest = hashlib.sha256("".join(ALPHABET[c] for c in colours).encode("ascii")).hexdigest()
        if ok:
            print("PASS %s: %s certified; %s [method=%s, sha256(colouring)=%s]"
                  % (path, statement(r, ks, n), msg, args.method, digest))
        else:
            print("FAIL %s: %s NOT certified; %s" % (path, statement(r, ks, n), msg))
            status = max(status, 1)
    return status


if __name__ == "__main__":
    sys.exit(main())
