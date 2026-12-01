from fractions import Fraction


def transport_moments(step, weights):
    # One cation and one anion with unit charges of opposite sign.
    # Return per-step moments; the same Einstein prefactor applies to both.
    signs = ((1, 1), (-1, -1), (1, -1), (-1, 1))
    assert all(w >= 0 for w in weights) and sum(weights) == 80
    mean_plus = mean_minus = tracer = collective = Fraction(0)
    for (a, b), w in zip(signs, weights):
        p = Fraction(w, 80)
        dx_plus, dx_minus = step * a, step * b
        mean_plus += p * dx_plus
        mean_minus += p * dx_minus
        tracer += p * (dx_plus ** 2 + dx_minus ** 2)
        collective += p * (dx_plus - dx_minus) ** 2
    assert mean_plus == mean_minus == 0
    # Independent time steps make both cumulative moments linear in time.
    return tracer, collective


baseline = transport_moments(1, (20, 20, 20, 20))
paired = transport_moments(2, (39, 39, 1, 1))
uncorrelated = transport_moments(2, (20, 20, 20, 20))
assert baseline == (2, 2)
assert paired == (8, Fraction(2, 5))
assert uncorrelated == (8, 8)

for label, (tracer, collective) in (
    ('illustrative baseline', baseline),
    ('fast co-moving ions', paired),
    ('fast independent ions', uncorrelated),
):
    print(f'{label}: Nernst-Einstein={float(tracer):g}, collective={float(collective):g}')

proxy_ratio = paired[0] / baseline[0]
charge_ratio = paired[1] / baseline[1]
assert proxy_ratio == 4 and charge_ratio == Fraction(1, 5)
assert uncorrelated[0] == paired[0] and uncorrelated[1] / paired[1] == 20
print(f'Co-moving candidate / baseline: proxy={float(proxy_ratio):g}x, charge transport={float(charge_ratio):g}x')
print('Identical full single-ion walk laws for both fast candidates, but 20x different charge transport.')
