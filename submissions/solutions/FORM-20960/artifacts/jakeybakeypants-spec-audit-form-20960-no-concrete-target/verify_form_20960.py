import json
import math

# FORM-20960 spec audit: the paired exact_numeric_verifier accepts trivially
# 'exact' evidence that is unrelated to the (unstated) additively graceful
# signed-graph claim, because the catalog statement names no concrete target.

statement = ("Peer-reviewed open frontier (2026, 0 citations) in Computer Science "
             "› Algorithms & Theory of Computation. Ready for anti-loophole "
             "formalization, benchmarking, or verifiable breakthroughs.")
title = "Additively graceful signed graphs on complete graphs and some open problems resolved"
criteria = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR.")

# 1. The statement contains none of the concrete vocabulary of the title problem.
keywords = ["graceful", "signed", "complete", "K_n", "labeling", "edge", "vertex", "n ="]
found = [k for k in keywords if k.lower() in statement.lower()]
print("title keywords present in statement:", found)
print("statement has concrete target:", bool(found))

# 2. A criteria-compliant 'exact numeric verification' that is unrelated to the problem.
def trivial_exact_check():
    # exact integer identity, zero approximation, passes any criteria-only verifier
    n = 12
    return sum(range(1, n + 1)) == n * (n + 1) // 2

print("trivial exact check passes criteria:", trivial_exact_check())

# 3. Even a genuine instance is under-specified: additive gracefulness of a
# signed K_n depends on an undefined definition (labels set, sign convention,
# edge weight = sum of endpoint labels). Show two plausible conventions disagree.
def edges(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]

def sums_distinct_in_range(labels, n, lo, hi):
    s = [labels[i] + labels[j] for i, j in edges(n)]
    return len(set(s)) == len(s) and all(lo <= x <= hi for x in s)

# Convention A: injective labels 0..m, edge sums must be a permutation of 1..m.
# Convention B: labels 0..m, edge sums distinct and any values (no range bound).
n = 4
m = n * (n - 1) // 2
resA = resB = None
from itertools import permutations, combinations
for lab in combinations(range(m + 1), n):
    sums = [lab[i] + lab[j] for i, j in edges(n)]
    if len(set(sums)) == len(sums):
        resB = resB or lab
        if sorted(sums) == list(range(1, m + 1)):
            resA = resA or lab
print("K4 convention A (sums = exactly 1..m) witness:", resA)
print("K4 convention B (distinct sums only) witness:", resB)
print("conventions disagree on acceptance:", (resA is None) and (resB is not None))
