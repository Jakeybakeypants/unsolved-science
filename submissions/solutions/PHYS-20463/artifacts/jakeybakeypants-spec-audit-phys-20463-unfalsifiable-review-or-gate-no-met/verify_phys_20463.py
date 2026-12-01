import math
import random

# PHYS-20463 spec audit.
# Source is a perspective/review ('Grand challenges and industry perspectives').
# Verification: tier3_hybrid_lab / protocol_peer_review, verifier_repo = verifiers/pending/phys-20463

criteria = ("Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review.")
statement = ("Peer-reviewed open frontier (2024, 110 citations) in Engineering > "
             "Materials Science & Engineering. Ready for anti-loophole formalization, "
             "benchmarking, or verifiable breakthroughs.")

print("=== Check 1: textual audit of the spec ===")
digits = sum(ch.isdigit() for ch in criteria)
print("numeric tokens in criteria:", digits)
keywords = ["conductivity", "porosity", "shrinkage", "uptake", "thermal", "sodium",
            "separator", "cycle", "capacity", "threshold", "tolerance", "mS/cm"]
found = [k for k in keywords if k in (criteria + statement).lower()]
print("observable/metric keywords present in criteria+statement:", found)
or_gate = " or " in criteria
print("stage-2 is a disjunction ('lab confirmation OR expert review'):", or_gate)
assert digits == 0 and not found and or_gate
print("=> no observable, threshold, dataset, or baseline is defined; the 'lab' part of")
print("   tier3_hybrid_lab is optional because expert review alone satisfies stage 2.")

# Check 2: unspecified 'in-silico screening' is non-identifiable.
# Synthetic, illustrative separator candidates (NOT measured data):
# (ionic cond mS/cm, electrolyte uptake %, thermal shrinkage % @150C [lower better],
#  porosity %, tensile MPa)
cands = {
    "PE_polyolefin":      (0.6, 120, 20.0, 40, 150),
    "glass_fiber":        (1.4, 300,  1.0, 70,  10),
    "PVDF_electrospun":   (1.8, 380,  8.0, 80,  25),
    "cellulose":          (1.1, 250,  2.0, 60,  60),
    "ceramic_coated_PE":  (0.9, 160,  4.0, 45, 140),
    "PI_nanofiber":       (1.6, 330,  0.5, 75,  45),
}
names = list(cands)
M = [list(cands[n]) for n in names]
higher_better = [True, True, False, True, True]
cols = list(zip(*M))
norm = []
for row in M:
    r = []
    for j, v in enumerate(row):
        lo, hi = min(cols[j]), max(cols[j])
        x = (v - lo) / (hi - lo)
        r.append(x if higher_better[j] else 1 - x)
    norm.append(r)

rng = random.Random(0)
wins = {n: 0 for n in names}
N = 5000
for _ in range(N):
    w = [rng.expovariate(1.0) for _ in range(5)]
    s = sum(w)
    w = [x / s for x in w]
    scores = [sum(a * b for a, b in zip(w, r)) for r in norm]
    wins[names[scores.index(max(scores))]] += 1
print("\n=== Check 2: 'best separator' vs unspecified weighting (5000 weight vectors) ===")
for n, c in sorted(wins.items(), key=lambda t: -t[1]):
    print(f"{n:20s} wins {c/N:6.1%}")
distinct = sum(1 for c in wins.values() if c > 0)
print("distinct winners:", distinct)
assert distinct >= 3

# Check 3: pass/fail depends entirely on unstated thresholds.
print("\n=== Check 3: pass count vs unstated thresholds (cond >= a, shrinkage <= b) ===")
counts = set()
for a in (0.5, 1.0, 1.5, 2.0):
    for b in (0.4, 2.0, 10.0, 25.0):
        k = sum(1 for n in names if cands[n][0] >= a and cands[n][2] <= b)
        counts.add(k)
        print(f"a={a:<4} b={b:<5} -> {k} of {len(names)} pass")
print("pass-count range:", min(counts), "to", max(counts))
assert min(counts) == 0 and max(counts) >= 5

# Check 4: a self-reported fabricated candidate dominates every real one; with
# no verifier (verifiers/pending) and an OR gate nothing can reject it.
fake = (5.0, 500, 0.0, 90, 200)
dominates = all(fake[j] >= max(cols[j]) if higher_better[j] else fake[j] <= min(cols[j])
                for j in range(5))
print("\n=== Check 4: fabricated self-reported 'separator' dominates all candidates:", dominates)
assert dominates
print("\nCONCLUSION: criteria define no observable, threshold, or machine check; the")
print("experimental stage is optional; 'best' is weight-dependent and pass/fail is")
print("threshold-dependent (0..all). Acceptance is unfalsifiable and gameable.")
