import math
import random

# FORM-21481: D3R Grand Challenge 2015 shape-similarity pose prediction (docking).
# Catalog says tier1_formal / exact_numeric_verifier / 'zero approximation'.
# The underlying science is an empirical ligand-pose RMSD benchmark. Stdlib only.


def rmsd(a, b):
    s = 0.0
    for p, q in zip(a, b):
        s += (p[0]-q[0])**2 + (p[1]-q[1])**2 + (p[2]-q[2])**2
    return math.sqrt(s / len(a))


def rmsd_sym(a, b, automorphisms):
    best = None
    for perm in automorphisms:
        r = rmsd([a[i] for i in perm], b)
        if best is None or r < best:
            best = r
    return best


print('=== Exploit 1: convention-dependent verdict (symmetry correction) ===')
n = 9
xs = [-6.0 + 1.5*i for i in range(n)]
ref = [(x, 0.0, 0.0) for x in xs]
# palindromic atom types, so reversing the labels gives a physically identical molecule
types = ['C', 'C', 'N', 'C', 'O', 'C', 'N', 'C', 'C']
assert types == types[::-1]
pose = [ref[n-1-i] for i in range(n)]  # identical geometry, labels reversed
ident = list(range(n))
rev = list(range(n))[::-1]
naive = rmsd(pose, ref)
sym = rmsd_sym(pose, ref, [ident, rev])
THR = 2.0
print('naive atom-index RMSD   = %.4f A -> %s' % (naive, 'PASS' if naive < THR else 'FAIL'))
print('symmetry-corrected RMSD = %.4f A -> %s' % (sym, 'PASS' if sym < THR else 'FAIL'))
assert naive > 7.0 and sym == 0.0
print('Same physical pose, opposite verdicts at the 2 A threshold: spec does not fix the RMSD definition.')

print()
print('=== Exploit 2: bitwise-exact numeric check is ill-posed for RMSD ===')
random.seed(12345)
diff_count = 0
trials = 200
for t in range(trials):
    N = 40
    r = [(random.uniform(-10, 10), random.uniform(-10, 10), random.uniform(-10, 10)) for _ in range(N)]
    p = [(x+random.gauss(0, 0.3), y+random.gauss(0, 0.3), z+random.gauss(0, 0.3)) for x, y, z in r]
    idx = list(range(N))
    random.shuffle(idx)
    r2 = [r[i] for i in idx]
    p2 = [p[i] for i in idx]
    a = rmsd(p, r)
    b = rmsd(p2, r2)  # same atom pairs, only summation order differs
    if a != b:
        diff_count += 1
print('identical pose/reference, atom order permuted: %d of %d trials give a different float RMSD' % (diff_count, trials))
assert diff_count > 0
print('A zero-tolerance equality check on RMSD is order-dependent; a tolerance is unspecified.')

print()
print('=== Exploit 3: no hidden test set; reference leakage gives perfect score ===')
leak = [tuple(c) for c in ref]
print('submitting the public reference coordinates -> RMSD = %r' % rmsd(leak, ref))
assert rmsd(leak, ref) == 0.0
print('No held-out complex, no prospective-prediction protocol, no method-provenance check: trivial exact 0.0.')

print()
print('=== Exploit 4: tier/criteria mismatch ===')
print('Criteria demand a Lean4/Coq proof or exact algebraic result, but the catalog statement states no theorem')
print('or numeric target. A vacuous proof of True would meet the literal wording. The source paper is an')
print('empirical docking evaluation, so tier1_formal / exact_numeric_verifier cannot adjudicate it.')
print('RESULT: specification loophole demonstrated.')
