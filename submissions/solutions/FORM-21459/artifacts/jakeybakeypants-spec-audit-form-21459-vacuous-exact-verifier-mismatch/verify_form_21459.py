import math
import random
from fractions import Fraction

# Pure standard library only (the previous attempt failed because numpy was missing).

spec = {
    "id": "FORM-21459",
    "title": "A Grand Challenge. 2. Phenotypic Profiling of a Natural Product Library on Parkinson's Patient-Derived Cells",
    "domain": "Formal Sciences",
    "subfield": "Artificial Intelligence & Machine Learning",
    "statement": "Peer-reviewed open frontier (2016, 18 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "source_journal": "J. Nat. Prod. (doi 10.1021/acs.jnatprod.6b00258)",
}

print("=== Part 1: domain / tier mismatch ===")
bio_terms = ["parkinson", "natural product", "patient-derived", "phenotypic"]
formal_terms = ["theorem", "lemma", "conjecture", "prove", "identity", "equation", "integer", "graph", "bound", "="]
title_l = spec["title"].lower()
stmt_l = spec["statement"].lower()
bio_hits = [t for t in bio_terms if t in title_l]
formal_hits = [t for t in formal_terms if t in stmt_l or t in title_l]
print("biology terms in title:", bio_hits)
print("formal/mathematical terms in title+statement:", formal_hits)
print("declared domain:", spec["domain"], "| tier:", spec["tier"], "| adapter:", spec["adapter"])
assert len(bio_hits) >= 3 and len(formal_hits) == 0

print()
print("=== Part 2: criteria-literal exact verifier is vacuous (no target bound to the problem) ===")

def literal_exact_verifier(claim):
    # Implements the criteria text literally: exact arithmetic, zero approximation.
    lhs = Fraction(claim["lhs"])
    rhs = Fraction(claim["rhs"])
    return lhs == rhs

claims = [
    {"note": "trivial arithmetic", "lhs": "1/2", "rhs": "2/4"},
    {"note": "unrelated identity", "lhs": "7", "rhs": "7"},
    {"note": "claims nothing about Parkinson's or natural products", "lhs": "0", "rhs": "0"},
]
passed = 0
for c in claims:
    ok = literal_exact_verifier(c)
    passed += ok
    print("accepted by exact verifier:", ok, "|", c["note"])
assert passed == len(claims)
print("Keys in the spec that identify a checkable target quantity:",
      [k for k in spec if k in ("target", "formal_statement", "theorem", "instance", "expected_value")])
assert not [k for k in spec if k in ("target", "formal_statement", "theorem", "instance", "expected_value")]

print()
print("=== Part 3: exact match to an empirical screening metric is gameable ===")

def simulate_screen(seed, n=2000, active_frac=0.02):
    rng = random.Random(seed)
    scores = []
    for i in range(n):
        active = rng.random() < active_frac
        mu = 3.0 if active else 0.0
        scores.append(rng.gauss(mu, 1.0))
    return scores

# (a) the same fixed 3-sigma hit rule gives different exact hit counts per seed
counts = []
for seed in range(6):
    s = simulate_screen(seed)
    counts.append(sum(1 for x in s if x >= 3.0))
print("hit counts at fixed threshold 3.0 over seeds 0-5:", counts)
assert len(set(counts)) > 1

# (b) an exact target hit count can be hit by tuning the threshold post hoc
s = simulate_screen(0)
sorted_s = sorted(s, reverse=True)
for target in (10, 50, 100, 200):
    thr = (sorted_s[target - 1] + sorted_s[target]) / 2.0
    got = sum(1 for x in s if x >= thr)
    print("target hits", target, "-> threshold %.4f gives exactly %d hits" % (thr, got))
    assert got == target

print()
print("RESULT: the spec's exact verifier accepts arbitrary trivial claims, has no formal target, and any")
print("empirical screening metric can be matched exactly by threshold or seed choice.")
