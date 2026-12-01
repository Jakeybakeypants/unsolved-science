from fractions import Fraction

# Extinction x is in units of a fixed reference extinction.
x = (1, 2, 4)
clouds = ((8, 1, 1), (8, 10, 1), (16, 3, 2), (24, 20, 3))
linear = tuple(2 * a for a in x)
quadratic = tuple(a * a for a in x)
assert linear[-1] * quadratic[0] != quadratic[-1] * linear[0]

for i, areas in enumerate(clouds, start=1):
    mu_linear = tuple(w * rate for w, rate in zip(areas, linear))
    mu_quadratic = tuple(w * rate for w, rate in zip(areas, quadratic))
    total = sum(mu_linear)
    assert total == sum(mu_quadratic)
    assert mu_linear != mu_quadratic
    mean_x = Fraction(sum(w * a for w, a in zip(areas, x)), sum(areas))
    p_linear = Fraction(mu_linear[-1], total)
    p_quadratic = Fraction(mu_quadratic[-1], total)
    assert p_quadratic == 2 * p_linear
    print(f'Cloud {i}: area={sum(areas)}, mean x={mean_x}, exact total under both laws={total}')
    print(f'  Bin means: beta=1 {mu_linear}; beta=2 {mu_quadratic}')
    print(f'  Fraction of expected protostars in highest bin: {p_linear} versus {p_quadratic}')

print('PASS: Distinct local slopes give identical integrated predictions on every fixed gas map.')
print('With independent Poisson bin counts, equal summed means imply identical distributions for each cloud total.')
