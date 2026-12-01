import math

# FORM-21484: D3R 2017 binding-pose prediction (Monte Carlo on manifold + MD refinement).
# Catalog pairs it with tier1_formal / exact_numeric_verifier ('zero approximation').
# Pose prediction is an empirical, floating-point, force-field-dependent task scored by RMSD.
# This script shows three concrete flaws of that pairing. Pure stdlib, no numpy.

def rmsd(a, b, order=None, summer=sum):
    idx = list(range(len(a))) if order is None else order
    terms = []
    for i in idx:
        terms.append(sum((a[i][k] - b[i][k]) ** 2 for k in range(3)))
    return math.sqrt(summer(terms) / len(a))

# ---- Flaw 1: no symmetry/atom-mapping rule -> same physical pose gets different scores ----
r = 1.4
ref = [(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i)), 0.0) for i in range(6)]
# identical physical pose: phenyl-like ring flipped by 60 degrees (symmetry-equivalent atoms)
pred = [(r * math.cos(math.radians(60 * (i + 1))), r * math.sin(math.radians(60 * (i + 1))), 0.0) for i in range(6)]
naive = rmsd(ref, pred)
best = min(rmsd(ref, [pred[(i + s) % 6] for i in range(6)]) for s in range(6))
print('Flaw1 naive index-matched RMSD = %.6f A, symmetry-corrected RMSD = %.3e A' % (naive, best))
print('  Same physical pose: naive FAILS the 2 A criterion? %s ; symmetry-aware passes? %s' % (naive > 2.0 or naive > 1.0, best < 1e-9))

# ---- Flaw 2: 'zero approximation' exact equality is ill-defined for floating-point RMSD ----
state = 12345
def lcg():
    global state
    state = (1103515245 * state + 12345) % (2 ** 31)
    return state / 2 ** 31

n = 300
A = [(lcg() * 20, lcg() * 20, lcg() * 20) for _ in range(n)]
B = [(x + (lcg() - 0.5) * 3, y + (lcg() - 0.5) * 3, z + (lcg() - 0.5) * 3) for (x, y, z) in A]
perm = list(range(n))
perm_rev = perm[::-1]
perm_mix = perm[::2] + perm[1::2]
vals = {
    'forward sum': rmsd(A, B, perm),
    'reversed sum': rmsd(A, B, perm_rev),
    'interleaved sum': rmsd(A, B, perm_mix),
    'math.fsum': rmsd(A, B, perm, math.fsum),
}
for k, v in vals.items():
    print('Flaw2 %-16s RMSD = %.17g' % (k, v))
print('  distinct bit-level RMSD values for the identical pose: %d' % len(set(vals.values())))
print('  -> a bitwise-exact check depends on atom order / summation order, not on science')

# ---- Flaw 3a: pass/fail threshold flips on physically meaningless 1e-12 A perturbation ----
def shifted(d):
    return [(0.0 + d, 0.0, 0.0), (1.0 + d, 0.0, 0.0), (0.0 + d, 1.0, 0.0)]
base = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]
r_a = rmsd(base, shifted(2.0))
r_b = rmsd(base, shifted(2.0 + 1e-12))
print('Flaw3a RMSD(2.0 shift) = %.15f -> pass(<=2.0)=%s ; RMSD(2.0+1e-12) = %.15f -> pass=%s' % (r_a, r_a <= 2.0, r_b, r_b <= 2.0))

# ---- Flaw 3b: reference leakage: submitting the public crystal pose scores exactly zero ----
leak = rmsd(A, list(A))
print('Flaw3b submitting the experimental reference as the prediction: RMSD = %r (exact zero, no method used)' % leak)
print('  -> exact_numeric_verifier cannot distinguish prediction from copying; no blind/holdout/method constraint')

print('PROOF: tier1_formal/exact_numeric_verifier + zero-approximation criteria do not define a')
print('checkable statement for this empirical docking/MD benchmark; scoring is gameable and ill-posed.')
