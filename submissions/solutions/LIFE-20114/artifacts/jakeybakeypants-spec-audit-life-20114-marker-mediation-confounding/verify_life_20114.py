from fractions import Fraction
from itertools import product


def distribution(marker_is_causal, intervention=None):
    joint = {(g, m, y): Fraction(0) for g, m, y in product((0, 1), repeat=3)}
    for g, u, r in product((0, 1), repeat=3):
        weight = Fraction(1, 2) * (Fraction(1, 5) if u else Fraction(4, 5))
        weight *= Fraction(1, 10) if r else Fraction(9, 10)
        natural_marker = g ^ u
        marker = natural_marker if intervention is None else intervention
        phenotype = (marker if marker_is_causal else natural_marker) ^ r
        joint[g, marker, phenotype] += weight
    assert sum(joint.values()) == 1
    return joint


def phenotype_risk(joint, genotype):
    cases = sum(p for (g, m, y), p in joint.items() if g == genotype and y == 1)
    total = sum(p for (g, m, y), p in joint.items() if g == genotype)
    return cases / total


def main():
    causal = distribution(True)
    proxy = distribution(False)
    distance = sum(abs(causal[cell] - proxy[cell]) for cell in causal) / 2
    accuracy = sum(p for (g, m, y), p in causal.items() if m == y)
    genotype_effect = phenotype_risk(causal, 1) - phenotype_risk(causal, 0)
    assert distance == 0
    assert accuracy == Fraction(9, 10)
    assert genotype_effect == Fraction(12, 25)
    print(f'Full observational joint distribution distance: {float(distance):.2f}')
    print(f'Marker prediction accuracy in both models: {float(accuracy):.0%}')
    print(f'Randomized genotype risk difference in both models: {float(genotype_effect):+.2f}')
    for genotype in (0, 1):
        effects = []
        for marker_is_causal in (True, False):
            risk_high = phenotype_risk(distribution(marker_is_causal, 1), genotype)
            risk_low = phenotype_risk(distribution(marker_is_causal, 0), genotype)
            effects.append(risk_high - risk_low)
        assert effects == [Fraction(4, 5), Fraction(0)]
        print(f'Genotype {genotype}, marker intervention risk difference: mediator {float(effects[0]):+.2f}, proxy {float(effects[1]):+.2f}')


if __name__ == '__main__':
    main()
