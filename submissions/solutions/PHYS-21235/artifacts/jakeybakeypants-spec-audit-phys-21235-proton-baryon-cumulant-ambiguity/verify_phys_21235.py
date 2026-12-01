from collections import defaultdict
from fractions import Fraction
from math import comb


def marginal(joint, observable):
    mass = defaultdict(Fraction)
    for (protons, neutrons), probability in joint.items():
        mass[observable(protons, neutrons)] += probability
    return dict(mass)


def cumulants(mass):
    assert sum(mass.values()) == 1
    mean = sum(count * probability for count, probability in mass.items())
    variance = sum(probability * (count - mean)**2 for count, probability in mass.items())
    fourth_moment = sum(probability * (count - mean)**4 for count, probability in mass.items())
    return mean, variance, fourth_moment - 3 * variance**2


proton_mass = {count: Fraction(comb(4, count), 16) for count in range(5)}
neutron_models = {
    'A': proton_mass,
    'B': {0: Fraction(1, 16), 2: Fraction(14, 16), 4: Fraction(1, 16)},
}
expected_baryon_ratios = {'A': Fraction(-1, 2), 'B': Fraction(1, 2)}
for name, neutron_mass in neutron_models.items():
    # Four protons and four neutrons exist in every event. Uncounted particles are outside acceptance.
    joint = {(p, n): pp * pn for p, pp in proton_mass.items() for n, pn in neutron_mass.items()}
    observed = marginal(joint, lambda p, n: p)
    baryons = marginal(joint, lambda p, n: p + n)
    assert observed == proton_mass
    assert cumulants(marginal(joint, lambda p, n: n))[0] == 2
    proton_mean, proton_c2, proton_c4 = cumulants(observed)
    baryon_mean, baryon_c2, baryon_c4 = cumulants(baryons)
    assert proton_mean == 2 and baryon_mean == 4
    assert proton_c4 / proton_c2 == Fraction(-1, 2)
    assert baryon_c4 / baryon_c2 == expected_baryon_ratios[name]
    print(f'Model {name}: identical proton PMF {list(map(str, observed.values()))}')
    print(f'Model {name}: proton C4/C2 = {proton_c4 / proton_c2}; baryon C2 = {baryon_c2}, C4 = {baryon_c4}, C4/C2 = {baryon_c4 / baryon_c2}')
print('The full proton distribution is identical, while the baryon C4/C2 changes sign.')
