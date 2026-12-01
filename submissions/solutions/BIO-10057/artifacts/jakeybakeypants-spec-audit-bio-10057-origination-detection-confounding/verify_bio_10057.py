from fractions import Fraction
from math import exp, factorial

# Equal-duration bins; each origination is independently recorded in its bin or missed.
models = {
    'origination pulse': ((20, 80), (Fraction(1, 2), Fraction(1, 2))),
    'detection pulse': ((50, 50), (Fraction(1, 5), Fraction(4, 5))),
}
means = []
ratios = []
for name, (rates, detection) in models.items():
    mu = tuple(rate * p for rate, p in zip(rates, detection))
    ratio = Fraction(rates[1], rates[0])
    means.append(mu)
    ratios.append(ratio)
    assert sum(rates) == 100
    print(f'{name}: true late/early rate ratio = {ratio}; expected recorded counts = {tuple(map(int, mu))}')

assert means[0] == means[1] == (10, 40)
assert ratios == [4, 1]
early, late = map(int, means[0])
probability = exp(-early - late) * early**early * late**late / (factorial(early) * factorial(late))
print(f'P(recorded counts = (10, 40)) under either model: {probability:.12f}')
print('By Poisson thinning, the means determine the joint count distribution: the likelihood ratio is exactly 1 for every possible observed count pair.')
