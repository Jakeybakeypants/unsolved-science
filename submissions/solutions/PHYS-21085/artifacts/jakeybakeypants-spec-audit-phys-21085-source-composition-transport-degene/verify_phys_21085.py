from fractions import Fraction as F

# Monoenergetic pairs in a common energy unit: helium at 4E yields four nucleons at E if fully disintegrated.
energies = (1, 2, 4)
arrival_p = tuple(map(F, (16, 8, 4)))
arrival_he = (F(2), F(1), F(1, 2))


def source_for(survival):
    injected_he = tuple(h / survival for h in arrival_he)
    injected_p = tuple(p - 4 * (1 - survival) * h for p, h in zip(arrival_p, injected_he))
    return injected_p, injected_he


def observe(survival, injected_p, injected_he):
    p = tuple(q + 4 * (1 - survival) * h for q, h in zip(injected_p, injected_he))
    he = tuple(survival * h for h in injected_he)
    return p, he


def energy(p, he):
    return sum(e * (q + 4 * h) for e, q, h in zip(energies, p, he))


def show(values):
    return ', '.join(map(str, values))


fractions = []
for survival in (F(3, 4), F(1, 2)):
    injected_p, injected_he = source_for(survival)
    assert all(q > 0 for q in injected_p + injected_he)
    predicted_p, predicted_he = observe(survival, injected_p, injected_he)
    residual = max(abs(a - b) for a, b in zip(predicted_p + predicted_he, arrival_p + arrival_he))
    assert residual == 0
    total = energy(injected_p, injected_he)
    assert total == energy(predicted_p, predicted_he) == 72
    helium_fraction = sum(4 * e * h for e, h in zip(energies, injected_he)) / total
    fractions.append(helium_fraction)
    print(f'Survival={survival}; injected helium energy fraction={helium_fraction}; total energy={total}')
    print(f'  Predicted protons: {show(predicted_p)}; predicted helium: {show(predicted_he)}; max exact residual={residual}')

assert fractions == [F(4, 9), F(2, 3)]
print(f'Exact difference in injected helium energy fraction: {abs(fractions[1] - fractions[0])}')
