#!/usr/bin/env python3
"""Spec audit repro for ARXC-30137 (stdlib only).

Shows two defects in the catalog entry, using only text copied from the entry:
 (1) the statement is truncated before the one clause that carries the open question;
 (2) the verification block (exact_numeric_verifier, 'exact numeric verification with
     zero approximation') cannot distinguish an order-optimal rate from a strictly
     suboptimal one, because 'order-optimal' is an asymptotic claim about a minimax rate.
     A finite exact-arithmetic certificate 'passes' a provably suboptimal rate.
"""
import math
from fractions import Fraction

STATEMENT = (
    "We ask whether interaction is necessary for order-optimal 1-bit mean estimation over "
    "nonparametric finite-moment classes. Adaptive threshold-query protocols achieve the "
    "order-optimal 1-bit minimax rate, and the same rate is attainable with general 1-bit "
    "queries using only one adaptive transition (i.e., two stages of querying). In the "
    "non-adaptive setting,..."
)
CRITERIA = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero "
            "approximation, submitted via reproducible PR.")

print("=== Defect 1: truncated statement ===")
print("length:", len(STATEMENT))
print("ends with:", repr(STATEMENT[-30:]))
truncated = STATEMENT.endswith("setting,...")
last_sentence = STATEMENT.split(". ")[-1]
print("last sentence:", repr(last_sentence))
print("last sentence has no predicate / result (ends 'In the non-adaptive setting,...'):", truncated)
for kw in ("lower bound", "rate", "suboptimal", "necessary", "theorem", "conjecture"):
    tail = last_sentence.lower()
    print(f"  keyword {kw!r} in final clause: {kw in tail}")
print("No definition of 'order-optimal', 'interaction', moment order, or the success criterion in text.")
assert truncated

print()
print("=== Defect 2: exact finite numeric check cannot certify an asymptotic rate ===")
print("criteria text:", CRITERIA)
# Optimal-rate proxy: R_opt(n) = 1/n.  Strictly suboptimal proxy: R_bad(n) = n^(-99/100).
# 'Order-optimal' means sup_n R_bad(n)/R_opt(n) < infinity.  Here the ratio is n^(1/100) -> infinity,
# so R_bad is NOT order-optimal. But an exact-integer certificate 'R_bad(n) <= 2*R_opt(n)' holds
# for every n <= 2^100  (n^(1/100) <= 2  <=>  n <= 2^100, checked in exact integer arithmetic).
C = 2
all_pass = True
for k in range(0, 101):
    n = 2 ** k
    # exact: n^(1/100) <= C  <=>  n <= C**100
    ok = n <= C ** 100
    all_pass &= ok
print(f"exact certificate 'R_bad(n) <= {C}*R_opt(n)' for n = 2^0..2^100 (zero approximation): {all_pass}")
n_fail = 2 ** 101
print("same certificate at n = 2^101:", n_fail <= C ** 100)
print("asymptotic ratio n^(1/100) at n=2^1000 =", float(Fraction(2) ** 10), "(unbounded as n->inf)")
assert all_pass and not (n_fail <= C ** 100)

# Log-factor version: ratio = ln n; bounded by C=50 for every n up to e^50 ~ 5e21.
C2 = 50
max_n = math.exp(C2)
print(f"log-factor suboptimal rate passes constant {C2} for all n <= {max_n:.3e}, yet ratio -> infinity")

print()
print("CONCLUSION: the entry (a) hides the clause that defines the actual question, and (b) pairs a")
print("yes/no asymptotic-minimax question with an exact_numeric_verifier whose 'zero approximation'")
print("check is satisfied by finite certificates for provably suboptimal rates; no acceptance")
print("predicate, formal class definitions, or Lean statement exist to separate real from fake claims.")
