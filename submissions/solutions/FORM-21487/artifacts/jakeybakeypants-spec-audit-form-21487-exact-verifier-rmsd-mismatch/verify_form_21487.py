import math
import random
from fractions import Fraction

# FORM-21487 spec-audit repro (stdlib only, no numpy).
# The paper is an EMPIRICAL docking benchmark (D3R GC4 macrocycle pose RMSD and
# affinity ranking). The catalog pairs it with tier1_formal / exact_numeric_verifier,
# 'zero approximation'. We show concretely that this pairing is ill-defined.

print('=== A. Zero-approximation float equality is not well-defined for RMSD ===')
rng = random.Random(12345)
n = 20000
sq = [10 ** rng.uniform(-8, 2) for _ in range(n)]  # per-atom squared deviations

def rmsd_from(order):
    s = 0.0
    for v in order:
        s += v
    return math.sqrt(s / n)

fwd = rmsd_from(sq)
rev = rmsd_from(list(reversed(sq)))
srt = rmsd_from(sorted(sq))
fs = math.sqrt(math.fsum(sq) / n)
exact_sum = sum(Fraction(v) for v in sq)  # exact rational sum of the same doubles
exact_val = math.sqrt(float(exact_sum / n))
vals = {'forward': fwd, 'reversed': rev, 'sorted': srt, 'fsum': fs, 'exact_rational': exact_val}
for k, v in vals.items():
    print(f'  {k:15s} RMSD = {v!r}')
distinct = len(set(vals.values()))
print('  distinct bit-patterns for the SAME pose/data:', distinct)
assert distinct > 1
print('  => an exact-equality check against a reference RMSD passes or fails purely')
print('     depending on summation order; criteria define no tolerance or rounding rule.')

print()
print('=== B. Symmetry convention flips pass/fail of an identical physical pose ===')
N = 12
R = 2.5

def ring(n=N, r=R):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0.25 * (-1) ** i)
            for i in range(n)]

def rmsd(a, b):
    return math.sqrt(math.fsum(sum((x - y) ** 2 for x, y in zip(p, q)) for p, q in zip(a, b)) / len(a))

ref = ring()
# Same physical molecule, same coordinates set; only the labels of chemically
# equivalent ring atoms are cyclically permuted by 6 (C12-symmetric scaffold).
pred = [ref[(i + 6) % N] for i in range(N)]
naive = rmsd(ref, pred)
sym_min = min(rmsd(ref, [pred[(i + k) % N] for i in range(N)]) for k in range(N))
THRESH = 2.0  # conventional D3R success threshold (Angstrom)
print(f'  index-matched RMSD      = {naive:.4f} A -> {"PASS" if naive < THRESH else "FAIL"}')
print(f'  symmetry-minimised RMSD = {sym_min:.4f} A -> {"PASS" if sym_min < THRESH else "FAIL"}')
assert naive > 4.9 and sym_min < 1e-12
print('  => one physically identical pose scores 5 A vs 0 A depending on an unspecified')
print('     atom-mapping convention; the spec names none (nor reference, threshold, or dataset).')

print()
print('=== C. Self-referential exact verification is tautological ===')

def exact_numeric_verifier(payload):
    # Best-case reading of 'exact numeric verification with zero approximation':
    # the only thing it can check is that the claimed number equals what the
    # submitted code recomputes, because no reference data/statement is specified.
    return payload['claimed'] == payload['recomputed']

bad_pose = [(x + 7.3, y, z) for x, y, z in ref]
bad_rmsd = rmsd(ref, bad_pose)
payload = {'claimed': bad_rmsd, 'recomputed': rmsd(ref, bad_pose)}
print(f'  absurd pose RMSD = {bad_rmsd:.4f} A, verifier accepts claim: {exact_numeric_verifier(payload)}')
assert exact_numeric_verifier(payload)
print('  => any self-consistent number passes; no scientific claim is actually tested.')

print()
print('RESULT: tier1_formal/exact_numeric_verifier cannot adjudicate this empirical')
print('benchmark problem; spec lacks theorem, reference data, RMSD protocol, tolerance.')
