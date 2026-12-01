from fractions import Fraction as F


def measure(risk):
    # U is unrecorded baseline severity: 0 is milder, 1 is more severe.
    # A is the initial care pathway and Y is survival at day 90.
    severity = (F(1, 2), F(1, 2))
    route = (F(4, 5), F(1, 5))
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for u in (0, 1):
        for a in (0, 1):
            assigned = route[u] if a else 1 - route[u]
            survival = risk[a][u]
            joint[a, 1] += severity[u] * assigned * survival
            joint[a, 0] += severity[u] * assigned * (1 - survival)
    observed = tuple(joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1))
    intervened = tuple(sum(severity[u] * risk[a][u] for u in (0, 1)) for a in (0, 1))
    return joint, observed, intervened


def main():
    # Within each row, survival probabilities are ordered milder, more severe.
    benefit = ((F(74, 100), F(69, 100)), (F(81, 100), F(76, 100)))
    harm = ((F(94, 100), F(64, 100)), (F(86, 100), F(56, 100)))
    j1, o1, i1 = measure(benefit)
    j2, o2, i2 = measure(harm)
    assert j1 == j2 == {(0, 0): F(3, 20), (0, 1): F(7, 20), (1, 0): F(1, 10), (1, 1): F(2, 5)}
    assert o1 == o2 == (F(7, 10), F(4, 5))
    d1, d2 = i1[1] - i1[0], i2[1] - i2[0]
    assert (d1, d2) == (F(7, 100), F(-8, 100))
    print('Identical full observed joint law in both worlds:', {k: str(v) for k, v in j1.items()})
    print('Observed survival: pathway 0 = 70%, pathway 1 = 80%; contrast = +10 percentage points')
    for name, risks, delta in (('Benefit world', i1, d1), ('Harm world', i2, d2)):
        print(f'{name}: intervention survival {float(risks[0]):.1%} vs {float(risks[1]):.1%}; causal effect {100 * float(delta):+.1f} percentage points')
    print('Exact non-identifiability: the entire observational distribution is unchanged while the causal sign reverses.')


if __name__ == '__main__':
    main()
