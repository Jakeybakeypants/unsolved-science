from fractions import Fraction as F
from itertools import product

# X is a disclosure format. Y is a binary favorable investor judgment.
# U is an unrecorded investor characteristic. All probabilities are exact.
models = {
    'format effect': ((F(1, 2), F(1, 2)),
                      ((F(23, 100), F(77, 100)), (F(23, 100), F(77, 100)))),
    'selection with reverse effect': ((F(1, 10), F(9, 10)),
                                      ((F(15, 100), F(5, 100)), (F(95, 100), F(85, 100)))),
}


def mass(p, bit):
    return p if bit else 1 - p


def summarize(exposure, response):
    assert all(0 < p < 1 for p in exposure)
    joint = {
        (x, y): sum(F(1, 2) * mass(exposure[u], x) * mass(response[u][x], y)
                    for u in (0, 1))
        for x, y in product((0, 1), repeat=2)
    }
    observed = [joint[x, 1] / (joint[x, 0] + joint[x, 1]) for x in (0, 1)]
    randomized = [sum(F(1, 2) * response[u][x] for u in (0, 1)) for x in (0, 1)]
    return joint, observed[1] - observed[0], randomized[1] - randomized[0]


results = {name: summarize(*model) for name, model in models.items()}
for name, (joint, observed, effect) in results.items():
    print(name)
    print('  P(X,Y) in order 00, 01, 10, 11:', ', '.join(map(str, joint.values())))
    print(f'  Observed contrast: {float(observed):+.2%}; randomized contrast: {float(effect):+.2%}')

first, second = results.values()
assert first[0] == second[0]
assert first[1] == second[1] == F(54, 100)
assert first[2] == F(54, 100) and second[2] == F(-10, 100)
print('Exact equality of the full observed law implies identical likelihoods for every IID observational dataset, regardless of sample size.')
print('The randomized effects have opposite signs and differ by 64 percentage points.')
