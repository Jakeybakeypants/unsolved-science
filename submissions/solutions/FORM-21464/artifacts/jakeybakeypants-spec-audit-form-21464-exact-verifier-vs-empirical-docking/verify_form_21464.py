import math
import random
import statistics

# FORM-21464 audit: the paper (CDOCKER + lambda-dynamics, D3R Grand Challenge 2)
# is about prospective docking-pose and relative-binding-free-energy prediction.
# The catalog assigns tier1_formal / exact_numeric_verifier with the criterion
# 'zero approximation'. This script uses synthetic stand-ins to show the
# mismatch quantitatively. It does not claim to reproduce the paper's data.

kT = 1.0
k1, k2 = 1.0, 1.5
EXACT_DF = 0.5 * kT * math.log(k2 / k1)  # analytic dF between two harmonic wells


def zwanzig(seed, n):
    rng = random.Random(seed)
    sigma = math.sqrt(kT / k1)
    acc = 0.0
    for _ in range(n):
        x = rng.gauss(0.0, sigma)
        acc += math.exp(-0.5 * (k2 - k1) * x * x / kT)
    return -kT * math.log(acc / n)


print('PART 1: a legitimate free-energy estimator can never pass a zero-approximation check')
ests = [zwanzig(s, 2000) for s in range(20)]
exact_hits = sum(1 for e in ests if e == EXACT_DF)
errs = [abs(e - EXACT_DF) for e in ests]
print('  exact dF = %.10f' % EXACT_DF)
print('  20 seeds, N=2000: mean est = %.6f, sd = %.6f' % (statistics.mean(ests), statistics.stdev(ests)))
print('  min |err| = %.3e, max |err| = %.3e' % (min(errs), max(errs)))
print('  bit-exact matches under tolerance 0: %d / 20' % exact_hits)
assert exact_hits == 0 and min(errs) > 0
distinct = len(set(ests))
print('  distinct values across seeds: %d (result depends on the seed, not on a well-defined answer)' % distinct)
assert distinct == 20


print('PART 2: lookup-table submission passes the exact verifier, honest method fails')
ref_rng = random.Random(1)
ref = [round(ref_rng.uniform(-12.0, -6.0), 2) for _ in range(10)]  # synthetic reference affinities


def exact_verifier(pred, reference, tol=0.0):
    return len(pred) == len(reference) and all(abs(p - r) <= tol for p, r in zip(pred, reference))


lookup = list(ref)  # hard-coded published answers, no docking or lambda-dynamics at all
hon_rng = random.Random(7)
honest = [r + hon_rng.gauss(0.0, 1.0) for r in ref]  # a method with ~1 kcal/mol error
print('  lookup-table passes exact verifier:', exact_verifier(lookup, ref))
print('  honest method (sd 1.0) passes exact verifier:', exact_verifier(honest, ref))
assert exact_verifier(lookup, ref) and not exact_verifier(honest, ref)
print('  honest method passes at tol=2.0 (arbitrary, unspecified):', exact_verifier(honest, ref, 2.0))


print('PART 3: a constant predictor beats a real but noisy method on RMSE, so the metric is gameable')


def rmse(p, r):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(p, r)) / len(r))


mean_ref = statistics.mean(ref)
const = [mean_ref] * len(ref)
noisy_rng = random.Random(3)
noisy = [r + noisy_rng.gauss(0.0, 2.0) for r in ref]
print('  RMSE constant = %.3f, RMSE noisy-but-informative = %.3f' % (rmse(const, ref), rmse(noisy, ref)))
try:
    statistics.correlation(const, ref)
    c_corr = 'defined'
except statistics.StatisticsError:
    c_corr = 'undefined (zero variance)'
print('  Pearson r constant: %s; noisy: %.3f' % (c_corr, statistics.correlation(noisy, ref)))
assert rmse(const, ref) < rmse(noisy, ref)

print('CONCLUSION: exact_numeric_verifier with zero approximation is unsatisfiable for honest')
print('estimators and trivially satisfiable by leaked reference values; no target quantity,')
print('reference data, metric, tolerance or prospective-ness guard is specified.')
