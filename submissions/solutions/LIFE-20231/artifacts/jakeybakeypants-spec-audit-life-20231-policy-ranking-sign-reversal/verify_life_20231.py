from fractions import Fraction as F

# A=0 is Goodlatte-Scott; A=1 is the Dairy Security Act.
# Synthetic identification test, not historical data or a model of either bill.
# U is an unobserved market stratum. Y is a margin of 2 or 6 dollars per cwt.
prior = (F(1, 2), F(1, 2))
assignment = ((F(4, 5), F(1, 5)), (F(1, 5), F(4, 5)))
models = {
    'positive effect': ((F(2, 5), F(2, 5)), (F(3, 5), F(3, 5))),
    'negative effect': ((F(3, 10), F(4, 5)), (F(1, 5), F(7, 10))),
}


def observed_joint(high):
    return tuple(
        sum(prior[u] * assignment[u][a] * (high[a][u] if y == 6 else 1 - high[a][u])
            for u in range(2))
        for a in range(2) for y in (2, 6)
    )


def policy_means(high):
    return tuple(sum(prior[u] * (2 + 4 * high[a][u]) for u in range(2))
                 for a in range(2))


joints = [observed_joint(high) for high in models.values()]
assert joints[0] == joints[1] == (F(3, 10), F(1, 5), F(1, 5), F(3, 10))
j = joints[0]
observed = tuple((2 * j[i] + 6 * j[i + 1]) / (j[i] + j[i + 1]) for i in (0, 2))
assert observed[1] - observed[0] == F(4, 5)
print('Joint probabilities in order (GS low, GS high, DSA low, DSA high):', ', '.join(map(str, j)))
print('Total variation distance between observable laws:', sum(abs(x - y) for x, y in zip(*joints)) / 2)
print(f'Observed DSA minus GS margin: {float(observed[1] - observed[0]):+.2f} dollars per cwt')
effects = []
for name, high in models.items():
    gs, dsa = policy_means(high)
    effects.append(dsa - gs)
    print(f'{name}: policy means GS={float(gs):.2f}, DSA={float(dsa):.2f}; DSA minus GS={float(dsa - gs):+.2f} dollars per cwt')
assert effects == [F(4, 5), -F(2, 5)]
print('Exact observational agreement and positive assignment overlap do not identify the policy ranking.')
