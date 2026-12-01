import random
import math

# Pure-stdlib toy demonstration (no numpy needed).
# PHYS-21231 criteria: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.'  Missing from the spec: the baseline itself,
# the scored observable (concentration vs transport), its binning/resolution, the seed
# policy, the ensemble size and any significance test.


def peak_density(xs, nbins):
    counts = [0] * nbins
    for x in xs:
        counts[min(nbins - 1, int(x * nbins))] += 1
    n = len(xs)
    w = 1.0 / nbins
    return max(counts) / n / w  # peak areal-density proxy (1.0 == uniform)


# ---------------------------------------------------------------
# Exploit 1: fixed-seed / best-of-N seed selection with IDENTICAL physics
# ---------------------------------------------------------------
def run_null(seed, n=300, nbins=20):
    rng = random.Random(seed)
    xs = [rng.random() for _ in range(n)]
    return peak_density(xs, nbins)


baseline_seed = 0
baseline_score = run_null(baseline_seed)
cand_scores = [run_null(s) for s in range(1, 201)]
best = max(cand_scores)
mean_c = sum(cand_scores) / len(cand_scores)
sd_c = math.sqrt(sum((c - mean_c) ** 2 for c in cand_scores) / (len(cand_scores) - 1))
frac_beat = sum(c > baseline_score for c in cand_scores) / len(cand_scores)

print('--- Exploit 1: seed cherry-picking with zero physical improvement ---')
print('baseline (seed 0) peak concentration factor: %.3f' % baseline_score)
print('candidate = SAME null model, 200 seeds: mean %.3f sd %.3f' % (mean_c, sd_c))
print('best-of-200 candidate score: %.3f  (relative gain %.1f%%)' % (best, 100 * (best / baseline_score - 1)))
print('fraction of identical-physics seeds that numerically beat baseline: %.2f' % frac_beat)
assert best > baseline_score
assert abs(mean_c - baseline_score) < 4 * sd_c  # no systematic difference: pure noise
print('=> a no-op candidate can report "objectively beating the baseline" by seed choice alone.')

# ---------------------------------------------------------------
# Exploit 2: observable/resolution ambiguity flips the ranking
# Model A: narrow convergence line (internal-wave slick) holding 30% of particles.
# Model B: broad convergence zone holding 60% of particles.
# Metric = 'concentration' = peak binned density, but bin width is unspecified.
# ---------------------------------------------------------------
def sample_model(seed, frac, lo, hi, n=20000):
    rng = random.Random(seed)
    xs = []
    for _ in range(n):
        if rng.random() < frac:
            xs.append(lo + (hi - lo) * rng.random())
        else:
            xs.append(rng.random())
    return xs


A = sample_model(1, 0.30, 0.50, 0.52)
B = sample_model(2, 0.60, 0.40, 0.60)

print('--- Exploit 2: ranking depends on unspecified bin width ---')
res = {}
for nb in (50, 5):
    a = peak_density(A, nb)
    b = peak_density(B, nb)
    res[nb] = (a, b)
    print('bins=%2d (width %.2f): A peak=%.2f  B peak=%.2f  winner=%s' % (nb, 1.0 / nb, a, b, 'A' if a > b else 'B'))
assert res[50][0] > res[50][1]   # fine bins: A wins
assert res[5][1] > res[5][0]     # coarse bins: B wins
print('=> the same two simulations swap rank depending on a free analysis parameter; the criteria fix none.')

# Exploit 3: the 'public baseline' is unspecified (verifier_repo is pending), so the
# author can choose a weak baseline, e.g. a perfectly uniform field scoring 1.0, which
# any nonzero clustering trivially beats.
weak_baseline = 1.0
print('--- Exploit 3: undefined baseline ---')
print('weak uniform-field baseline = %.1f; model A scores %.2f at 50 bins -> "beats baseline" by %.0fx' % (weak_baseline, res[50][0], res[50][0] / weak_baseline))
assert res[50][0] > 5 * weak_baseline
print('PROOF COMPLETE')
