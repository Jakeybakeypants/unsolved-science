from fractions import Fraction as F
from itertools import product

# Each tuple contains (event probability, elliptic-flow amplitude).
steady = ((F(1), F(1, 10)),)
intermittent = ((F(3, 4), F(0)), (F(1, 4), F(1, 5)))

# Given a uniform event plane psi and amplitude v, particles are iid with
# azimuth density (1 + 2*v*cos(2*(phi-psi))) / (2*pi).
# Only Fourier indices 0 and +/-2 occur. Integrating over psi kills
# every joint coefficient whose indices do not sum to zero.
def coefficient(ensemble, modes):
    if sum(modes) != 0 or any(m not in (-2, 0, 2) for m in modes):
        return F(0)
    order = sum(m != 0 for m in modes)
    return sum(weight * v**order for weight, v in ensemble)

for ensemble in (steady, intermittent):
    assert sum(weight for weight, _ in ensemble) == 1
    assert all(weight >= 0 and 0 <= v <= F(1, 2) for weight, v in ensemble)

for n in (1, 2):
    differences = [abs(coefficient(steady, modes) - coefficient(intermittent, modes))
                   for modes in product((-2, 0, 2), repeat=n)]
    assert max(differences) == 0
    print(f'{n}-particle law: max Fourier coefficient difference = {max(differences)}')

for label, ensemble, expected in (
    ('steady', steady, -F(1, 10000)),
    ('intermittent', intermittent, F(1, 5000)),
):
    two = coefficient(ensemble, (2, -2))
    four = coefficient(ensemble, (2, 2, -2, -2))
    cumulant = four - 2 * two**2
    assert two == F(1, 100) and cumulant == expected
    print(f'{label}: two-particle moment = {two}; four-particle moment = {four}; c2{{4}} = {cumulant}')
