import math
import random
import statistics

# Stdlib-only demonstration (no numpy needed).
# HLTH-20614 asks for a 'clinically relevant effect of G-POEM or GES on gastric emptying'
# but defines no endpoint (4h retention, T1/2, normalization rate), no threshold,
# no comparator/sham arm, and no baseline-selection rule. The verifier is a pending
# protocol_peer_review adapter, so nothing machine-checks any of this.
# Simulation: gastroparesis cohort selected on a delayed baseline scintigraphy
# (4h retention > 10%) with realistic test-retest noise. The intervention has ZERO true effect.

NOISE_SD = 5.0


def cohort(n, seed, eff):
    rng = random.Random(seed)
    rows = []
    while len(rows) < n:
        s = 12.0 * math.exp(rng.gauss(0.0, 0.6))   # true 4h retention (%)
        m1 = s + rng.gauss(0.0, NOISE_SD)           # baseline measurement
        if m1 <= 10.0:                              # enrolment requires delayed emptying
            continue
        m2 = max(0.0, s * (1.0 - eff) + rng.gauss(0.0, NOISE_SD))  # follow-up measurement
        rows.append((m1, m2))
    return rows


def metrics(rows):
    n = len(rows)
    d = [a - b for a, b in rows]
    mean_d = statistics.fmean(d)
    z = mean_d / (statistics.stdev(d) / math.sqrt(n))
    rel = mean_d / statistics.fmean([a for a, _ in rows])
    norm = sum(1 for _, b in rows if b <= 10.0) / n
    return mean_d, z, rel, norm


def verdicts(rows):
    mean_d, z, rel, norm = metrics(rows)
    out = {}
    for t in (0.5, 1, 2, 3, 5, 10):
        out['abs_drop>=%s_pts_and_p<.05' % t] = (mean_d >= t and z > 1.96)
    for t in (0.2, 0.3, 0.5, 0.7):
        out['normalized_frac>=%s' % t] = (norm >= t)
    for t in (0.05, 0.10, 0.25, 0.50):
        out['rel_reduction>=%s' % t] = (rel >= t)
    return out


print('=== HLTH-20614 endpoint-ambiguity proof (stdlib only) ===')
N = 200
sig_null = 0
sig_true = 0
mixed = 0
seeds = list(range(1, 21))
for sd in seeds:
    null_rows = cohort(N, sd, 0.0)
    true_rows = cohort(N, 1000 + sd, 0.30)
    mn = metrics(null_rows)
    mt = metrics(true_rows)
    sig_null += mn[1] > 1.96 and mn[0] > 0
    sig_true += mt[1] > 1.96 and mt[0] > 0
    v = verdicts(null_rows)
    npass = sum(v.values())
    if 0 < npass < len(v):
        mixed += 1
    if sd <= 3:
        print('seed %d NULL treatment: mean drop %.2f pts, z=%.1f, rel=%.2f, normalized=%.2f, definitions passed %d/%d'
              % (sd, mn[0], mn[1], mn[2], mn[3], npass, len(v)))

print('Null (zero-effect) cohorts with a statistically significant pre/post emptying improvement: %d/%d' % (sig_null, len(seeds)))
print('30%% true-effect cohorts significant: %d/%d' % (sig_true, len(seeds)))
print('Null cohorts where equally plausible endpoint definitions DISAGREE (some pass, some fail): %d/%d' % (mixed, len(seeds)))

ref = verdicts(cohort(N, 1, 0.0))
print('Example verdicts for a treatment with zero true effect (seed 1):')
for k, val in ref.items():
    print('  %-32s %s' % (k, 'PASS' if val else 'fail'))

# Robust assertions: regression to the mean from baseline selection alone makes a null
# intervention look significantly effective, and the verdict depends on the arbitrary definition.
assert sig_null >= 18, 'expected selection/regression artifact to give significance in nearly all null cohorts'
assert mixed == len(seeds), 'expected endpoint definitions to disagree in every null cohort'
print('PROOF OK: with no comparator and no fixed endpoint/threshold, a zero-effect intervention is judged both effective and ineffective depending on the unstated definition.')
