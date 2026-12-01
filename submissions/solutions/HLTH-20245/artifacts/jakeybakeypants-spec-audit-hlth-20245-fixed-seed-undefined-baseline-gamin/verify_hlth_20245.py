import random
import statistics

# Pure-stdlib demo (no numpy needed). Python 3.12 provides random.binomialvariate.
# HLTH-20245 verification: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# compute_runs_on = contributor_local. The spec names no model, no baseline,
# no metric, no replicate count, no significance rule, and no seed ownership.
# Here a placebo 'vaccination strategy' with ZERO true effect is shown to
# 'objectively beat the public baseline' by choosing the seed.

N = 300
R0 = 1.3
I0 = 1


def outbreak(rng, coverage=0.0, efficacy=0.0):
    s = N - I0
    # leaky-free 'all-or-nothing' immunisation of the susceptible pool
    vacc = rng.binomialvariate(s, coverage * efficacy) if coverage * efficacy > 0 else 0
    s -= vacc
    i = I0
    total = I0
    p = R0 / N
    while i > 0 and s > 0:
        new = rng.binomialvariate(s, 1.0 - (1.0 - p) ** i)
        s -= new
        total += new
        i = new
    return total


def benchmark_score(seed, reps=5, coverage=0.0, efficacy=0.0):
    rng = random.Random(seed)
    return statistics.fmean(outbreak(rng, coverage, efficacy) for _ in range(reps))


# 'Public baseline': no vaccination, run once with a fixed published seed.
BASELINE_SEED = 12345
baseline = benchmark_score(BASELINE_SEED)

# Contributor-local candidate: a PLACEBO (coverage=0, efficacy=0), i.e. the
# identical model. The contributor is free to pick the container's seed.
results = []
for seed in range(2000):
    results.append((benchmark_score(seed), seed))
beats = [r for r in results if r[0] < baseline]
best_score, best_seed = min(results)
improvement = 100.0 * (baseline - best_score) / baseline

print('Baseline (no vaccine, seed %d): mean attack size = %.2f' % (BASELINE_SEED, baseline))
print('Placebo candidate (zero true effect), seeds searched: 2000')
print('  seeds on which placebo "beats" baseline: %d / 2000 (%.1f%%)' % (len(beats), 100.0 * len(beats) / 2000))
print('  best seed %d: mean attack size = %.2f  -> claimed improvement %.1f%%' % (best_seed, best_score, improvement))

# Honest evaluation of the SAME two (identical) strategies on many fresh seeds.
rng_a = random.Random(777001)
rng_b = random.Random(777002)
REPS = 2000
a = [outbreak(rng_a) for _ in range(REPS)]
b = [outbreak(rng_b) for _ in range(REPS)]
ma, mb = statistics.fmean(a), statistics.fmean(b)
se = (statistics.variance(a) / REPS + statistics.variance(b) / REPS) ** 0.5
print('Fresh-seed truth (%d reps each): baseline=%.2f placebo=%.2f diff=%.2f (SE %.2f, z=%.2f)'
      % (REPS, ma, mb, ma - mb, se, (ma - mb) / se))

# Run-to-run spread of a 5-replicate score shows why a single fixed-seed comparison is meaningless.
sd5 = statistics.pstdev([r[0] for r in results])
print('Std dev of the 5-replicate benchmark score across seeds: %.2f (%.0f%% of mean)' % (sd5, 100.0 * sd5 / ma))

assert len(beats) > 0
assert improvement > 20.0, improvement
assert abs(ma - mb) < 3.5 * se
print('PROOF: a zero-effect strategy satisfies "objectively beating the public baseline" by seed selection;')
print('the true difference is statistically indistinguishable from 0. The criteria cannot separate a real vaccination strategy from noise.')
