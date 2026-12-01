import math
import itertools
from fractions import Fraction

# Stdlib only. Demonstrates three defects in FORM-21476's specification.

print('=== FORM-21476 spec audit repro ===')

# ---------------------------------------------------------------
# Defect 1: exact_numeric_verifier is vacuous / unbound to the problem.
# The criteria say 'exact algebraic/numeric verification with zero approximation'
# but define no instance, no target quantity, no input format. Any exact
# identity satisfies a verifier that checks only 'exactness'.
# ---------------------------------------------------------------
def naive_exact_verifier(claimed, recomputed):
    # exactly what the criteria literally demand: zero approximation
    return Fraction(claimed) == Fraction(recomputed)

trivial_ok = naive_exact_verifier(Fraction(2), Fraction(1) + Fraction(1))
print('Defect 1: trivial identity 1+1=2 accepted by criteria-literal verifier:', trivial_ok)
assert trivial_ok

# ---------------------------------------------------------------
# Defect 2: pose RMSD is not well defined without symmetry handling.
# A benzene-like ligand ring flipped 180 deg about the para axis is
# physically identical, but atom-index RMSD flags it as a failure at the
# standard 2.0 A docking success threshold.
# ---------------------------------------------------------------
bond = 1.40
ring = []
for k in range(6):
    ang = math.radians(60 * k)
    ring.append((bond * math.cos(ang), bond * math.sin(ang), 0.0))

# 180-degree flip about the x axis (para axis through atoms 0 and 3):
# y -> -y, z -> -z. Atom i goes to atom (6-i)%6's position.
flipped = [(x, -y, -z) for (x, y, z) in ring]
# apply a small 0.5 A shift along z (a good pose)
poseB = [(x, y, z + 0.5) for (x, y, z) in flipped]

def rmsd(a, b):
    s = 0.0
    for p, q in zip(a, b):
        s += sum((pi - qi) ** 2 for pi, qi in zip(p, q))
    return math.sqrt(s / len(a))

naive = rmsd(ring, poseB)

# symmetry-corrected: minimum over ring automorphisms (dihedral group D6)
best = float('inf')
for shift in range(6):
    for direction in (1, -1):
        perm = [(direction * i + shift) % 6 for i in range(6)]
        permuted = [poseB[j] for j in perm]
        best = min(best, rmsd(ring, permuted))
print('Defect 2: naive atom-index RMSD = %.3f A (fails 2.0 A cutoff: %s)' % (naive, naive > 2.0))
print('          symmetry-corrected RMSD = %.3f A (passes: %s)' % (best, best <= 2.0))
assert naive > 2.0 and best <= 2.0

# ---------------------------------------------------------------
# Defect 3: ranking by interaction-graph/fingerprint matching has ties,
# so the 'ranking' (and top-1 success) is not identifiable without a
# specified tie-break rule. The outcome flips depending on input order.
# ---------------------------------------------------------------
ref = {'HB:ASP102', 'HB:SER55', 'PI:PHE88', 'HYD:LEU30', 'HYD:VAL36', 'SALT:ASP102'}
poses = {
    'A': ({'HB:ASP102', 'HB:SER55', 'PI:PHE88', 'HYD:LEU30'}, 6.1),
    'B': ({'HB:ASP102', 'PI:PHE88', 'HYD:LEU30', 'HYD:VAL36'}, 0.9),
    'C': ({'HB:SER55', 'HYD:LEU30', 'HYD:VAL36', 'SALT:ASP102'}, 3.5),
    'D': ({'HB:ASP102', 'HYD:LEU30', 'HB:TYR9', 'HB:LYS7'}, 2.8),
}

def jaccard(a, b):
    return Fraction(len(a & b), len(a | b))

scores = {k: jaccard(v[0], ref) for k, v in poses.items()}
print('Defect 3: exact Jaccard scores:', {k: str(v) for k, v in scores.items()})

outcomes = {}
for order in itertools.permutations(poses.keys()):
    ranked = sorted(order, key=lambda k: -scores[k])  # stable sort: ties keep input order
    top = ranked[0]
    outcomes[order] = (top, poses[top][1])

tops = {}
for order, (top, r) in outcomes.items():
    tops[top] = r
success = sum(1 for (t, r) in outcomes.values() if r <= 2.0)
total = len(outcomes)
print('          distinct top-1 poses under tie-break orderings:', {k: v for k, v in sorted(tops.items())})
print('          top-1 success (RMSD<=2.0 A) in %d of %d orderings (%.1f%%)' % (success, total, 100.0 * success / total))
assert 0 < success < total
assert len(tops) >= 2

print('RESULT: spec admits vacuous exact checks, RMSD ambiguity (1.98+ A vs 0.5 A for the same pose), and non-identifiable ranking outcomes.')
