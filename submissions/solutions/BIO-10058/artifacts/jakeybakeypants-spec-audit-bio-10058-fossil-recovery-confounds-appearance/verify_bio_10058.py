from fractions import Fraction
from math import exp, isclose

# Each pair gives the underlying occurrence rate and fossil recovery probability.
models = {
    '20-fold rise in underlying occurrences': ((1, Fraction(1, 5)), (20, Fraction(1, 5))),
    '20-fold rise in fossil recovery': ((20, Fraction(1, 100)), (20, Fraction(1, 5))),
}

# Independent Poisson thinning gives an observed mean of rate times recovery probability.
observed_means = {}
for name, bins in models.items():
    early, late = (rate * recovery for rate, recovery in bins)
    observed_means[name] = (early, late)
    probability = exp(-float(early)) * (1 - exp(-float(late)))
    assert isclose(probability, 0.803735176, abs_tol=1e-9)
    print(f'{name}: observed means = ({early}, {late})')
    print(f'  P(no early fossils and at least one late fossil) = {probability:.9f}')

assert set(observed_means.values()) == {(Fraction(1, 5), Fraction(4))}
print('Identical Poisson means in independent bins imply identical likelihoods for every count pair.')
print('Total variation distance between the joint count distributions: 0 (exact).')
