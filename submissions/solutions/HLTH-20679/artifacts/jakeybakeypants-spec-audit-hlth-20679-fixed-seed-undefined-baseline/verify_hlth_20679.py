import random
import math

# HLTH-20679: tier2_simulation / docker_benchmark, criteria:
# 'fixed-seed benchmark container objectively beating the public baseline'.
# The spec defines no simulator, endpoint, cohort size, baseline value, seed policy or
# significance rule. This toy cohort uses an illustrative post-completion-pneumonectomy
# mortality of 15 percent. Both arms are IDENTICAL (no real clinical benefit), so any
# 'win' on the fixed seed is pure noise.

P_DEATH = 0.15
N = 60


def arm_mortality(seed, salt):
    r = random.Random(seed * 1000003 + salt)
    return sum(1 for _ in range(N) if r.random() < P_DEATH) / N


def gap(seed):
    # positive means the candidate 'beats' baseline (lower mortality)
    return arm_mortality(seed, 1) - arm_mortality(seed, 2)


# 1. Gamer scans seeds because the spec lets the submitter pick the fixed seed
gaps = [(gap(s), s) for s in range(3000)]
best_gap, best_seed = max(gaps)
wins = sum(1 for g, _ in gaps if g > 0)

# 2. Honest re-evaluation on fresh seeds the gamer never saw
fresh = [gap(s) for s in range(100000, 100600)]
fresh_mean = sum(fresh) / len(fresh)
sd = math.sqrt(sum((x - fresh_mean) ** 2 for x in fresh) / (len(fresh) - 1))
se = sd / math.sqrt(len(fresh))

print('true effect between arms: 0 (identical mortality %.2f)' % P_DEATH)
print('cohort size per arm: %d' % N)
print('best seed found: %d, claimed absolute mortality reduction: %.3f' % (best_seed, best_gap))
print('seeds out of 3000 where candidate strictly beats baseline: %d' % wins)
print('fresh-seed mean gap: %.4f (SE %.4f), z = %.2f' % (fresh_mean, se, fresh_mean / se))

assert best_gap >= 0.10, 'expected a large spurious win on the fixed seed'
assert abs(fresh_mean) < 3 * se + 1e-9, 'fresh seeds should show no effect'
print('PROOF: a null policy attains a %.1f point mortality reduction on a chosen fixed seed;' % (best_gap * 100))
print('the effect vanishes on fresh seeds. Spec has no seed policy, baseline or significance rule.')
