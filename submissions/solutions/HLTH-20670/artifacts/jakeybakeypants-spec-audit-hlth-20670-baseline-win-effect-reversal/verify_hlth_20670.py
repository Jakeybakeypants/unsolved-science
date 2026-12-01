from fractions import Fraction as F

# Each row is (population weight, treatment propensity, recovery under
# control, recovery under treatment) for one latent patient stratum.
randomized = [(F(1), F(1, 2), F(3, 10), F(7, 10))]
confounded = [
    (F(1, 2), F(1, 10), F(9, 40), F(1, 40)),
    (F(1, 2), F(9, 10), F(39, 40), F(31, 40)),
]


def observed_law(rows):
    law = {}
    for t in (0, 1):
        for y in (0, 1):
            law[t, y] = F(0)
            for mass, propensity, p0, p1 in rows:
                p_t = propensity if t else 1 - propensity
                p_y = p1 if t else p0
                law[t, y] += mass * p_t * (p_y if y else 1 - p_y)
    assert sum(law.values()) == 1
    return law


def causal_effect(rows):
    return sum(mass * (p1 - p0) for mass, _, p0, p1 in rows)


def brier(law, prediction):
    return sum(mass * (prediction[t] - y) ** 2 for (t, y), mass in law.items())


law_a = observed_law(randomized)
law_b = observed_law(confounded)
assert law_a == law_b
assert sum(mass for (_, y), mass in law_a.items() if y) == F(1, 2)
pooled = {0: F(1, 2), 1: F(1, 2)}
arm_rate = {t: law_a[t, 1] / (law_a[t, 0] + law_a[t, 1]) for t in (0, 1)}
for name, rows, law in [('Randomized', randomized, law_a), ('Confounded', confounded, law_b)]:
    base = brier(law, pooled)
    score = brier(law, arm_rate)
    assert (base, score) == (F(1, 4), F(21, 100))
    print(f'{name}: pooled Brier {float(base):.2f}, candidate Brier {float(score):.2f}, causal risk difference {100 * float(causal_effect(rows)):+.0f} pp')
assert causal_effect(randomized) == F(2, 5)
assert causal_effect(confounded) == -F(1, 5)
print('Identical observed joint probabilities P(T,Y):')
for (t, y), mass in law_a.items():
    print(f'  T={t}, Y={y}: {mass}')
print('Same observed recovery contrast in both worlds: +40 pp')
print('Same baseline improvement in both worlds: 0.04 Brier points (16%)')
print('The causal effects differ by 60 pp and have opposite signs.')
