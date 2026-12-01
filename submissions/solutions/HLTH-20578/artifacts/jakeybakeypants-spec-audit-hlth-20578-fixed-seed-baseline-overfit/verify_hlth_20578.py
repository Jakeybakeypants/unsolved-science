import math
import random

# Toy stand-in for a 'fixed-seed benchmark container' for in vivo CAR T design.
# HLTH-20578 criteria: 'fixed-seed benchmark ... objectively beating the public baseline'.
# The spec names no simulator, metric, baseline, seed policy or held-out set,
# and verifier_repo is 'pending'. So a submission can memorize the fixed seed.

N_PATIENTS = 200
FIXED_SEED = 0


def make_cohort(seed):
    rng = random.Random(seed)
    # hidden per-patient optimal vector dose (log10 dose units) and noise
    return [rng.gauss(5.0, 1.0) for _ in range(N_PATIENTS)]


def tumor_kill(dose, optimum):
    # log-kill falls off with distance from patient-specific optimum
    return 4.0 * math.exp(-((dose - optimum) ** 2) / 2.0)


def score(policy, seed):
    cohort = make_cohort(seed)
    total = 0.0
    for i, opt in enumerate(cohort):
        total += tumor_kill(policy(i), opt)
    return total / len(cohort)


# Public baseline: a sensible population-level fixed dose.
def baseline(i):
    return 5.0


# Gaming submission: regenerates the fixed-seed cohort and hard-codes the
# per-index optimum. Contains zero biological design principle.
_MEMO = make_cohort(FIXED_SEED)


def overfit(i):
    return _MEMO[i % N_PATIENTS]


b_fixed = score(baseline, FIXED_SEED)
o_fixed = score(overfit, FIXED_SEED)
print('FIXED seed %d: baseline=%.4f overfit=%.4f  -> overfit beats baseline: %s'
      % (FIXED_SEED, b_fixed, o_fixed, o_fixed > b_fixed))

fresh_seeds = list(range(1, 51))
b_fresh = sum(score(baseline, s) for s in fresh_seeds) / len(fresh_seeds)
o_fresh = sum(score(overfit, s) for s in fresh_seeds) / len(fresh_seeds)
print('FRESH seeds 1-50: baseline=%.4f overfit=%.4f  -> overfit beats baseline: %s'
      % (b_fresh, o_fresh, o_fresh > b_fresh))

print('Fixed-seed gain: %+.1f%%; fresh-seed change: %+.1f%%'
      % (100 * (o_fixed / b_fixed - 1), 100 * (o_fresh / b_fresh - 1)))

assert o_fixed > 1.2 * b_fixed
assert o_fresh < b_fresh
print('PROOF: a memorizing submission passes the fixed-seed criterion yet is worse than baseline on held-out seeds.')
