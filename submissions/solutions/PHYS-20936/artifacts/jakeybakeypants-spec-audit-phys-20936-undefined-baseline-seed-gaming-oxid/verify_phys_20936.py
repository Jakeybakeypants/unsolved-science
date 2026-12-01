import math
import random

TRUE_D = 0.5  # 1D unbiased walk, unit jump, one jump per step: D = 1/2


def estimate_d(seed, n_walkers=50, n_steps=50):
    rng = random.Random(seed)
    total = 0.0
    for _ in range(n_walkers):
        x = 0
        for _ in range(n_steps):
            x += 1 if rng.random() < 0.5 else -1
        total += x * x
    return total / n_walkers / (2.0 * n_steps)


# Part 1: fixed-seed overfitting. Same physics, same code, only the seed differs.
ests = [estimate_d(s) for s in range(100)]
best_seed = max(range(100), key=lambda s: ests[s])
worst_seed = min(range(100), key=lambda s: ests[s])
mean_est = sum(ests) / len(ests)
sd = math.sqrt(sum((e - mean_est) ** 2 for e in ests) / (len(ests) - 1))
print('true D = %.3f' % TRUE_D)
print('seed-to-seed D range: %.3f (seed %d) .. %.3f (seed %d), sd=%.3f' % (
    ests[worst_seed], worst_seed, ests[best_seed], best_seed, sd))
print('best-seed overshoot vs truth: %+.1f%%' % (100 * (ests[best_seed] / TRUE_D - 1)))
print('worst-seed undershoot vs truth: %+.1f%%' % (100 * (ests[worst_seed] / TRUE_D - 1)))
assert ests[best_seed] > TRUE_D * 1.10, 'expected a seed that beats truth by >10%'

# Part 2: observable conflation. Tracer (self) diffusion D* = f * D_random_walk,
# f = correlation factor (Bardeen-Herring) for the vacancy mechanism.
# Chemical diffusion differs again (Darken / thermodynamic factor).
f_table = {'square_2D': 0.46694, 'diamond': 0.5, 'bcc': 0.72722, 'fcc': 0.78145}
for name, f in f_table.items():
    print('%-10s f=%.5f -> uncorrelated random-walk D overstates tracer D by %.1f%%' % (
        name, f, 100 * (1 / f - 1)))
worst = max(1 / f - 1 for f in f_table.values())
assert worst > 1.0
print('A submission reporting the uncorrelated D (or a seed-picked one) can claim to beat an')
print('unspecified baseline by 28-114%% with zero physical modeling of oxide defects.')
