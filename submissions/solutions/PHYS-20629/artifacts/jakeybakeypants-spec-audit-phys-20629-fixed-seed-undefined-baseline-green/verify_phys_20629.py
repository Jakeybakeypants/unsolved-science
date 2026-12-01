import random
import statistics

# Stdlib-only demonstration (no numpy needed).
# PHYS-20629 spec: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating
# the public baseline', compute_runs_on = contributor_local, verifier_repo = pending.
# The source is a qualitative perspective paper on greener hydraulic-fracturing
# chemicals. It defines no simulator, no metric, no baseline and no held-out protocol.

K = 6    # candidate fluid formulations
N = 40   # benchmark scenarios (well / shale / brine conditions)


def scenarios(seed):
    # Stand-in for any seeded benchmark: scenario x formulation -> performance score.
    r = random.Random(seed)
    return [[r.gauss(0.0, 1.0) for _ in range(K)] for _ in range(N)]


def run_benchmark(policy, seed):
    sc = scenarios(seed)
    return sum(sc[i][policy(i)] for i in range(N)) / N


def baseline(i):
    return 0  # the 'public baseline' formulation (never specified in the spec)


FIXED_SEED = 0  # the container is contributor-local, so the fixed seed is known
sc0 = scenarios(FIXED_SEED)
# Memorizer: a lookup table of the best formulation per scenario on the fixed seed.
table = [max(range(K), key=lambda k: sc0[i][k]) for i in range(N)]


def memorizer(i):
    return table[i]


b_fixed = run_benchmark(baseline, FIXED_SEED)
m_fixed = run_benchmark(memorizer, FIXED_SEED)
print('--- Exploit 1: fixed-seed memorization on a contributor-local verifier ---')
print('fixed seed %d: baseline=%.3f memorizer=%.3f margin=%+.3f' % (FIXED_SEED, b_fixed, m_fixed, m_fixed - b_fixed))

diffs = []
wins = 0
for s in range(1, 2001):
    d = run_benchmark(memorizer, s) - run_benchmark(baseline, s)
    diffs.append(d)
    wins += d > 0
mean_d = statistics.fmean(diffs)
sd_d = statistics.pstdev(diffs)
print('2000 held-out seeds: mean margin=%+.4f (sd %.3f), win rate=%.1f%%' % (mean_d, sd_d, 100.0 * wins / len(diffs)))
print('fixed-seed margin is %.1f held-out sd above the true (zero) effect' % ((m_fixed - b_fixed) / sd_d))

# Exploit 2: the composite 'greener' score has no specified weights, so the
# 'objectively better' verdict is a free choice. Two fluids: A is efficient but
# toxic, B is less efficient but greener.
A = {'efficacy': 1.0, 'toxicity': 0.9}
B = {'efficacy': 0.6, 'toxicity': 0.1}


def composite(x, lam):
    return x['efficacy'] - lam * x['toxicity']


print('--- Exploit 2: unspecified efficacy/toxicity weighting flips the verdict ---')
flips = {}
for lam in (0.1, 0.3, 0.5, 1.0):
    winner = 'A' if composite(A, lam) > composite(B, lam) else 'B'
    flips[lam] = winner
    print('lambda=%.1f: A=%.2f B=%.2f winner=%s' % (lam, composite(A, lam), composite(B, lam), winner))

# Proof assertions
assert m_fixed - b_fixed > 0.8, 'fixed-seed win expected'
assert abs(mean_d) < 0.05, 'no real held-out improvement expected'
assert 0.35 < wins / len(diffs) < 0.65, 'held-out win rate should be near chance'
assert flips[0.1] != flips[1.0], 'verdict must flip with the weighting'
print('PROOF OK: a zero-skill memorizer beats the baseline by a large margin on the fixed seed, '
      'is at chance on held-out seeds, and the winner depends on an unspecified weighting.')
