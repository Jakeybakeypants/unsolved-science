import math
import random

# HLTH-20489 spec-audit repro (stdlib only).
# The spec says: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.' It defines no simulator, no outcome
# metric, no baseline, no hold-out seeds, and verifier_repo is 'pending'.
# We model the most generic version of that verifier: a fixed-seed virtual
# haemodialysis cohort in which a diet policy picks a per-patient dose and is
# scored against a baseline policy. A policy that memorises the fixed-seed
# cohort 'beats the baseline' by a large margin and loses to it on fresh seeds.

FIXED_SEED = 12345   # a fixed seed that is public in a contributor-local container
N = 400              # virtual patients


def make_cohort(seed, n=N):
    rng = random.Random(seed)
    xs, opt = [], []
    for _ in range(n):
        x = rng.gauss(0.0, 1.0)      # observable covariate (e.g. pre-dialysis K/phosphate)
        u = rng.gauss(0.0, 0.7)      # hidden patient-specific factor
        xs.append(x)
        opt.append(0.5 * x + u)      # unobserved optimal dietary adjustment
    return xs, opt


def mean_loss(policy, seed):
    xs, opt = make_cohort(seed)
    tot = 0.0
    for i, (x, o) in enumerate(zip(xs, opt)):
        d = policy(i, x)
        tot += (o - d) ** 2
    return tot / len(xs)


# Public baseline: standard one-size-fits-all guidance (dose adjustment 0).
def baseline(i, x):
    return 0.0


# Honest policy: uses only the observable covariate.
def honest(i, x):
    return 0.5 * x


# Gaming policy: lookup table keyed on patient index, built from the fixed seed.
_, _table = make_cohort(FIXED_SEED)


def memoriser(i, x):
    return _table[i % len(_table)]


def summarize(name, policy, seeds):
    vals = [mean_loss(policy, s) for s in seeds]
    return sum(vals) / len(vals)


fresh_seeds = list(range(1000, 1050))

b_fixed = mean_loss(baseline, FIXED_SEED)
h_fixed = mean_loss(honest, FIXED_SEED)
m_fixed = mean_loss(memoriser, FIXED_SEED)

b_fresh = summarize('baseline', baseline, fresh_seeds)
h_fresh = summarize('honest', honest, fresh_seeds)
m_fresh = summarize('memoriser', memoriser, fresh_seeds)

print('Mean squared dietary-adjustment error (lower is better)')
print('%-10s fixed-seed=%.4f   fresh-seeds(50)=%.4f' % ('baseline', b_fixed, b_fresh))
print('%-10s fixed-seed=%.4f   fresh-seeds(50)=%.4f' % ('honest', h_fixed, h_fresh))
print('%-10s fixed-seed=%.4f   fresh-seeds(50)=%.4f' % ('memoriser', m_fixed, m_fresh))

improvement_fixed = 1.0 - m_fixed / b_fixed
print('Memoriser improvement over baseline on fixed seed: %.1f%%' % (100 * improvement_fixed))
print('Memoriser change vs baseline on fresh seeds: %+.1f%%' % (100 * (m_fresh / b_fresh - 1.0)))

# Second ambiguity: the unspecified metric decides the winner.
# Two policies, two plausible outcome metrics (mean error vs worst-case error).


def worst_loss(policy, seed):
    xs, opt = make_cohort(seed)
    return max((o - policy(i, x)) ** 2 for i, (x, o) in enumerate(zip(xs, opt)))


def shrink(i, x):
    return 0.5 * x   # same as honest


def aggressive(i, x):
    return 0.5 * x + (0.9 if x > 0 else -0.9) * 0.0 + 0.0


def bold(i, x):
    return 0.8 * x   # over-adjusts for high-covariate patients


mean_h = mean_loss(honest, FIXED_SEED)
mean_b = mean_loss(bold, FIXED_SEED)
worst_h = worst_loss(honest, FIXED_SEED)
worst_b = worst_loss(bold, FIXED_SEED)
print('Metric dependence (fixed seed): honest mean=%.3f worst=%.3f | bold mean=%.3f worst=%.3f'
      % (mean_h, worst_h, mean_b, worst_b))

# Proof assertions
assert m_fixed < 1e-12, 'memoriser should be exact on the fixed seed'
assert improvement_fixed > 0.99, 'memoriser should look like a ~100% improvement in-seed'
assert m_fresh > b_fresh * 1.5, 'memoriser should be much worse than baseline out of seed'
assert h_fresh < b_fresh, 'a genuine policy generalises'
print('PROOF: a fixed-seed benchmark with an unspecified baseline/metric is passed by a pure memoriser '
      '(~100%% in-seed gain, %.0f%% worse than baseline on fresh seeds).' % (100 * (m_fresh / b_fresh - 1.0)))
