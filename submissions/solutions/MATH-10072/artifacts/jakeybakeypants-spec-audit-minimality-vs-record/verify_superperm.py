#!/usr/bin/env python3
"""Machine verifier for MATH-10072 (superpermutations). Standard library only.

Input: a JSON file (or '-' for stdin) of the form
    {"n": 6, "string": "123456123451..."}
where the string uses only the digits 1..n.

Checks
  1. 1 <= n <= MAX_N (runtime cap; the rules below are hard-coded, never read
     from the payload).
  2. The string uses only the symbols '1'..str(n).
  3. Every one of the n! permutations of 1..n occurs as a contiguous substring
     (sliding window of width n; a window counts when its n symbols are distinct).
Reports
  - length, number of distinct permutations covered, missing count, whether every
    permutation occurs exactly once (OEIS A180632's name uses "exactly once"),
  - the proven lower bound n! + (n-1)! + (n-2)! + n - 3 (n >= 2), from
    "A lower bound on the length of the shortest superpattern" (Anonymous 4chan
    Poster, Houston, Pantone, Vatter, 2018), linked from OEIS A180632,
  - the known minimum for n <= 5 (OEIS A180632 data: 1, 3, 9, 33, 153),
  - for n >= 6, the shortest length known to us with its source (records, not
    proven minima),
  - a classification: below_proven_lower_bound (impossible; indicates a bug),
    equals_known_minimum, above_known_minimum, below_record_unproven_minimal,
    ties_record, above_record.

Exit status: 0 iff the string is a valid superpermutation for n. A valid string
is NOT a proof of minimality: "smallest" needs a lower-bound proof, which this
script only reports, never establishes.
"""
import itertools
import json
import math
import sys

MAX_N = 9

# OEIS A180632 data (offset 0): 0, 1, 3, 9, 33, 153. Proven minimum lengths.
KNOWN_MINIMUM = {1: 1, 2: 3, 3: 9, 4: 33, 5: 153}

# Best lengths known (upper bounds only). Sources: OEIS A180632 comments.
RECORDS = {
    6: (872, "Houston 2014, arXiv:1408.5108 (OEIS A180632: a(6) <= 872)"),
    7: (5906, "Egan, February 2019 (OEIS A180632 comment by R. Houston, Mar 11 2019)"),
    8: (46205, "Egan, October 2018 (OEIS A180632 comment: a(8) <= 46205)"),
    9: (408966, "Egan, October 2018 (OEIS A180632 comment: a(9) <= 408966)"),
}


def lower_bound(n):
    """Proven lower bound n! + (n-1)! + (n-2)! + n - 3 for n >= 2; 1 for n = 1."""
    if n == 1:
        return 1
    f = math.factorial
    return f(n) + f(n - 1) + f(n - 2) + n - 3


def recursive_length(n):
    """Length of the classic recursive construction: sum_{k=1..n} k!."""
    return sum(math.factorial(k) for k in range(1, n + 1))


def egan_upper_bound(n):
    """n! + (n-1)! + (n-2)! + (n-3)! + n - 3 for n >= 7 (Egan 2018, per OEIS A180632)."""
    f = math.factorial
    return f(n) + f(n - 1) + f(n - 2) + f(n - 3) + n - 3


def verify(payload):
    errors = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["payload must be a JSON object"]}
    unknown = sorted(set(payload) - {"n", "string"})
    n = payload.get("n")
    s = payload.get("string")
    if isinstance(n, bool) or not isinstance(n, int):
        return {"valid": False, "errors": ["'n' must be an integer"]}
    if not 1 <= n <= MAX_N:
        return {"valid": False, "errors": [f"'n' must satisfy 1 <= n <= {MAX_N}"]}
    if not isinstance(s, str):
        return {"valid": False, "errors": ["'string' must be a string"]}
    alphabet = {str(i) for i in range(1, n + 1)}
    bad = sorted(set(s) - alphabet)
    if bad:
        errors.append(f"symbols outside 1..{n}: {bad[:10]}")

    counts = {}
    if not bad:
        for i in range(len(s) - n + 1):
            w = s[i:i + n]
            if len(set(w)) == n:
                counts[w] = counts.get(w, 0) + 1
    total = math.factorial(n)
    covered = len(counts)
    missing = total - covered
    if not bad and missing:
        example = next("".join(p) for p in itertools.permutations(sorted(alphabet))
                       if "".join(p) not in counts)
        errors.append(f"{missing} of {total} permutations missing, e.g. {example}")
    valid = not errors
    L = len(s)
    lb = lower_bound(n)

    result = {
        "n": n,
        "length": L,
        "valid": valid,
        "permutations_total": total,
        "permutations_covered": covered,
        "permutations_missing": missing,
        "each_permutation_exactly_once": valid and all(c == 1 for c in counts.values()),
        "proven_lower_bound": lb,
        "proven_lower_bound_formula": "n! + (n-1)! + (n-2)! + n - 3" if n >= 2 else "trivial (n = 1)",
        "recursive_construction_length": recursive_length(n),
        "errors": errors,
    }
    if unknown:
        result["ignored_payload_keys"] = unknown
    if n in KNOWN_MINIMUM:
        m = KNOWN_MINIMUM[n]
        result["known_minimum"] = m
        result["known_minimum_source"] = "OEIS A180632 (n=5: Chaffin 2014; confirmed by Concorde in arXiv:1408.5108)" if n == 5 else "OEIS A180632"
        if valid:
            result["classification"] = ("below_proven_lower_bound" if L < m
                                        else "equals_known_minimum" if L == m
                                        else "above_known_minimum")
    else:
        rec, src = RECORDS[n]
        result["record_length"] = rec
        result["record_source"] = src
        result["minimum_known"] = False
        if n >= 7:
            result["egan_upper_bound"] = egan_upper_bound(n)
        if valid:
            if L < lb:
                result["classification"] = "below_proven_lower_bound"
            elif L < rec:
                result["classification"] = "below_record_unproven_minimal"
            elif L == rec:
                result["classification"] = "ties_record"
            else:
                result["classification"] = "above_record"
    if valid and L < lb:
        result["valid"] = False
        result["errors"].append("length below proven lower bound: verifier or bound is wrong")
    result["note"] = ("valid means 'contains every permutation'; it is not a proof that the "
                      "string is the smallest. Minimality for n >= 6 is open.")
    return result


def main(argv):
    if len(argv) != 2:
        print("usage: verify_superperm.py <payload.json | ->", file=sys.stderr)
        return 2
    text = sys.stdin.read() if argv[1] == "-" else open(argv[1], encoding="utf-8").read()
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as e:
        print(json.dumps({"valid": False, "errors": [f"invalid JSON: {e}"]}))
        return 1
    result = verify(payload)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
