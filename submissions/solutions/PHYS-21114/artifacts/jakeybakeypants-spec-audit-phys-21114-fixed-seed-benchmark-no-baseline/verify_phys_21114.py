import math
import random

# PHYS-21114: tier2_simulation / docker_benchmark, criteria:
# 'fixed-seed benchmark objectively beating the public baseline'.
# The source is a literature review (microplastics in drinking water) with no
# defined simulation, metric, baseline, or seed. Demonstrate that with a free
# choice of seed and metric, a null 'method' beats a null 'baseline'.

def simulate(seed, n=20):
    # Toy 'microplastic concentration estimate' benchmark: pure noise, no model.
    rng = random.Random(seed)
    truth = 10.0
    return [truth + rng.gauss(0, 5) for _ in range(n)]

def rmse(xs, truth=10.0):
    return math.sqrt(sum((x - truth) ** 2 for x in xs) / len(xs))

# Baseline and 'submission' are statistically IDENTICAL generators.
baseline_seed = 0
base = rmse(simulate(baseline_seed))

# Contributor picks the seed (the criteria never fix it) and reports the best.
best_seed, best = None, 1e9
for s in range(1, 2001):
    r = rmse(simulate(s))
    if r < best:
        best, best_seed = r, s

print("baseline RMSE (seed 0):", round(base, 4))
print("cherry-picked seed:", best_seed, "RMSE:", round(best, 4))
print("improvement: %.1f%%" % (100 * (base - best) / base))
assert best < base

# Held-out check: same 'method' on fresh seeds shows no real gain.
held = [rmse(simulate(s)) for s in range(10001, 10501)]
mean_held = sum(held) / len(held)
print("mean RMSE on 500 unseen seeds:", round(mean_held, 4))
print("baseline beaten on held-out mean:", mean_held < base)
print("RESULT: fixed-seed 'beats baseline' is satisfiable by seed selection alone;")
print("no baseline, metric, observable, size range or seed is specified.")
