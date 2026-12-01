from fractions import Fraction
from itertools import product


DESIGN = {
    (0, 0): Fraction(1, 2),
    (1, 0): Fraction(1, 4),
    (0, 1): Fraction(1, 4),
}


def outcome(own, peer, interaction):
    return 10 + 3 * own - 2 * peer + interaction * own * peer


def outcomes(assignment, interaction):
    a, b = assignment
    return outcome(a, b, interaction), outcome(b, a, interaction)


def observed_law(interaction):
    return {(z, outcomes(z, interaction)): mass for z, mass in DESIGN.items()}


def conditional_mean(law, own_access):
    weighted_sum = sum(p * y[0] for (z, y), p in law.items() if z[0] == own_access)
    mass = sum(p for (z, y), p in law.items() if z[0] == own_access)
    return weighted_sum / mass


def policy_mean(assignment, interaction):
    return Fraction(sum(outcomes(assignment, interaction)), 2)


def main():
    models = (5, -2)
    first, second = (observed_law(g) for g in models)
    assert sum(first.values()) == sum(second.values()) == 1
    tv = sum(abs(first.get(key, 0) - second.get(key, 0)) for key in first.keys() | second.keys()) / 2
    contrast = conditional_mean(first, 1) - conditional_mean(first, 0)
    effects = tuple(policy_mean((1, 1), g) - policy_mean((0, 0), g) for g in models)
    direct_gains = tuple(outcome(1, peer, g) - outcome(0, peer, g) for g, peer in product(models, (0, 1)))
    assert tv == 0
    assert contrast == Fraction(11, 3)
    assert min(direct_gains) == 1
    assert effects == (6, -1)
    print(f'Exact total variation of observed assignment-outcome laws: {tv}')
    print(f'Shared observed own-access contrast: {contrast}')
    print(f'Minimum direct gain holding peer access fixed: {min(direct_gains)}')
    print(f'Universal rollout versus no access: {effects[0]} versus {effects[1]}')


if __name__ == '__main__':
    main()
