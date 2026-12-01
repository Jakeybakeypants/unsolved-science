from fractions import Fraction as F
from random import Random


def observed_joint(propensity, risk):
    return tuple(
        sum(F(1, 2) * (propensity[u] if d else 1 - propensity[u])
            * (risk[u][d] if y else 1 - risk[u][d]) for u in range(2))
        for d in range(2) for y in range(2)
    )


def intervention_contrast(risk):
    return sum(F(1, 2) * (row[1] - row[0]) for row in risk)


# D is diabetes status at baseline; Y is later depression; U is unobserved.
world_a = ((F(1, 2), F(1, 2)), ((F(26, 100), F(69, 100)),) * 2)
world_b = ((F(1, 5), F(4, 5)), ((F(10, 100), F(5, 100)),
                                     (F(90, 100), F(85, 100))))
a, b = observed_joint(*world_a), observed_joint(*world_b)
assert a == b == tuple(F(n, 200) for n in (74, 26, 31, 69))


def brier(joint, predictions):
    return sum(joint[2*d + y] * (predictions[d] - y)**2
               for d in range(2) for y in range(2))


forecast = tuple(a[2*d + 1] / (a[2*d] + a[2*d + 1]) for d in range(2))
prevalence = a[1] + a[3]
baseline = (prevalence,) * 2
assert brier(a, forecast) == brier(b, forecast) < brier(a, baseline)


def fixed_seed_score(joint, predictions):
    rng = Random(20757)
    counts = [0] * 4
    cutoffs = [int(200 * sum(joint[:i])) for i in (1, 2, 3)]
    for _ in range(10000):
        draw = rng.randrange(200)
        counts[sum(draw >= cutoff for cutoff in cutoffs)] += 1
    return brier(tuple(F(n, 10000) for n in counts), predictions)


score = fixed_seed_score(a, forecast)
base_score = fixed_seed_score(a, baseline)
assert score == fixed_seed_score(b, forecast) < base_score
assert base_score == fixed_seed_score(b, baseline)
effect_a, effect_b = (intervention_contrast(w[1]) for w in (world_a, world_b))
assert effect_a == F(43, 100) and effect_b == F(-5, 100)
print('Shared observed cell probabilities:', *(str(p) for p in a))
print(f'Population Brier: baseline={float(brier(a, baseline)):.6f}, forecast={float(brier(a, forecast)):.6f}')
print(f'Fixed-seed Brier in both worlds: baseline={float(base_score):.6f}, forecast={float(score):.6f}')
print(f'Interventional risk differences: world A={float(effect_a):+.2%}, world B={float(effect_b):+.2%}')
