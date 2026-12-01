import math
import random
from fractions import Fraction

# FORM-21518 spec as catalogued (verification block only needs the relevant fields)
spec = {
    "title": "Binding pose and affinity prediction in the 2016 D3R Grand Challenge 2 using the Wilma-SIE method",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
    "statement": "Peer-reviewed open frontier (2017, 6 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
}

print("=== A. Spec has no concrete, checkable claim ===")
required_for_empirical_benchmark = ["dataset", "metric", "threshold", "reference_data", "split", "target"]
text = (spec["statement"] + " " + spec["verification"]["criteria"]).lower()
missing = [k for k in required_for_empirical_benchmark if k.replace("_", " ") not in text]
print("missing items:", missing)
assert len(missing) == len(required_for_empirical_benchmark)

# Literal exact_numeric_verifier: checks exact equality of two rationals supplied by the submitter.
def exact_numeric_verifier(claim):
    return Fraction(claim["lhs"]) == Fraction(claim["rhs"])

# Vacuous submission: pose RMSD of a reference pose against itself is exactly 0.
vacuous = {"lhs": "0", "rhs": "0", "note": "RMSD(ref, ref) = 0"}
print("vacuous 'Wilma-SIE pose prediction' claim accepted:", exact_numeric_verifier(vacuous))
assert exact_numeric_verifier(vacuous)

print()
print("=== B. 'Zero approximation' is incompatible with RMSD (a square root) in floats ===")
print("math.sqrt(2)**2 == 2 ?", math.sqrt(2) ** 2 == 2)
assert math.sqrt(2) ** 2 != 2
# Pose whose exact RMSD^2 is 4 + 1e-20 A^2: exactly above the 2 A success cutoff.
d2 = Fraction(4) + Fraction(1, 10 ** 20)
exact_ok = d2 <= 4
float_ok = math.sqrt(float(d2)) <= 2.0
print("exact rational verdict (RMSD<=2A):", exact_ok)
print("float verdict (RMSD<=2A):         ", float_ok)
assert (not exact_ok) and float_ok
print("=> exact and float verifiers disagree; spec does not say which governs.")

print()
print("=== C. Empirical affinity ranking cannot be exact; best-of-K random guessing passes ===")
n = 102  # illustrative ligand count for an affinity-ranking set
rng = random.Random(21518)  # fixed seed: reviewers cannot tell resampling from skill
truth = [rng.gauss(0, 1) for _ in range(n)]

def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0] * len(v)
    for pos, i in enumerate(order):
        r[i] = pos
    return r

def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    d2s = sum((x - y) ** 2 for x, y in zip(ra, rb))
    m = len(a)
    return 1 - 6 * d2s / (m * (m * m - 1))

K = 2000
best = -1.0
for _ in range(K):
    guess = [rng.random() for _ in range(n)]  # no physics, no docking, pure noise
    rho = spearman(guess, truth)
    best = max(best, rho)
sigma = 1 / math.sqrt(n - 1)
print(f"null sd of Spearman rho at n={n}: {sigma:.3f}")
print(f"best of {K} random predictors: rho = {best:.3f}  (~{best / sigma:.1f} sigma)")
assert best > 0.2
print("=> a threshold-style empirical claim is gameable by resubmission/selection; the spec has no")
print("   held-out blind set, attempt limit, or multiple-testing control.")
print()
print("CONCLUSION: tier1_formal/exact_numeric_verifier is mismatched to an empirical docking-benchmark")
print("paper; the literal verifier accepts vacuous claims and the empirical reading is gameable.")
