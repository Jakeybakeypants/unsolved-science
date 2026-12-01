from fractions import Fraction

# FORM-21360: LGE-CMR left-atrial scar segmentation grand challenge (2013, empirical benchmark).
# Catalog assigns tier1_formal / exact_numeric_verifier ('zero approximation').
# This script uses only the stdlib and a deterministic synthetic wall-pixel model.

N = 1000  # wall pixels


def dice(a, b):
    return Fraction(2 * len(a & b), len(a) + len(b))


def burden(a):
    return Fraction(len(a), N)


def exact_verifier(pred, truth):
    # what 'exact numeric verification with zero approximation' reduces to for a segmentation task
    return pred == truth


# Two expert manual delineations of the same scan (ground truth is observer-dependent)
obs1 = set(range(0, 100))
obs2 = set(range(0, 80)) | set(range(150, 170))

print('=== 1. Ground truth is not unique: exact criterion is ill-posed ===')
print('inter-observer Dice =', dice(obs1, obs2), '=', float(dice(obs1, obs2)))
print('exact match to obs1 passes obs1:', exact_verifier(obs1, obs1), '| passes obs2:', exact_verifier(obs1, obs2))
assert not exact_verifier(obs1, obs2)
assert dice(obs1, obs2) < 1

print()
print('=== 2. Leakage: copying the reference label is the unique exact-optimal answer ===')
copy = set(obs1)
print('copy-of-label exact pass:', exact_verifier(copy, obs1), 'Dice =', dice(copy, obs1))
# Any genuine algorithm with even 1 pixel error fails the exact criterion
real_algo = set(range(0, 99)) | {500}
print('genuine algorithm (98 TP, 1 FP, 2 FN) exact pass:', exact_verifier(real_algo, obs1), 'Dice =', float(dice(real_algo, obs1)))
assert exact_verifier(copy, obs1) and not exact_verifier(real_algo, obs1)

print()
print('=== 3. Metric conflation: Dice and scar-burden error rank methods in opposite order ===')
truth = obs1
A = set(range(0, 90))                      # conservative, high overlap
B = set(range(0, 50)) | set(range(500, 550))  # half-wrong location, exact burden
dA, dB = dice(A, truth), dice(B, truth)
eA, eB = abs(burden(A) - burden(truth)), abs(burden(B) - burden(truth))
print('A: Dice=%.4f burden_err=%.4f' % (float(dA), float(eA)))
print('B: Dice=%.4f burden_err=%.4f' % (float(dB), float(eB)))
print('Dice winner:', 'A' if dA > dB else 'B', '| burden-error winner:', 'A' if eA < eB else 'B')
assert dA > dB and eB < eA

print()
print('=== 4. Observer-dependent ranking ===')
dA2, dB2 = dice(A, obs2), dice(B, obs2)
print('vs obs2: A Dice=%.4f, B Dice=%.4f' % (float(dA2), float(dB2)))
print('A overlap with obs1 vs obs2:', float(dA), float(dA2))

print()
print('RESULT: an exact/zero-approximation verifier is either unsatisfiable for real algorithms,')
print('or satisfied trivially by copying a label; no statement, data split, or metric is specified.')
