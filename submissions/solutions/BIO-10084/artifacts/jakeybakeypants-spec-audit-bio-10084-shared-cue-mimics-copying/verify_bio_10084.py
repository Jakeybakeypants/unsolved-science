from fractions import Fraction as F
from itertools import product


def likelihood(error, observed, expected):
    return 1 - error if observed == expected else error


def main():
    pairs = list(product((0, 1), repeat=2))
    cue_error = F(1, 10)
    copy_error = F(9, 50)
    copying = {(a, b): F(1, 2) * likelihood(copy_error, b, a)
               for a, b in pairs}
    shared = {(a, b): sum(F(1, 2) * likelihood(cue_error, a, u)
                          * likelihood(cue_error, b, u) for u in (0, 1))
              for a, b in pairs}
    assert sum(copying.values()) == sum(shared.values()) == 1
    tv = sum(abs(copying[p] - shared[p]) for p in pairs) / 2
    agreement = sum(copying[a, a] for a in (0, 1))
    copy_do = [likelihood(copy_error, 1, a) for a in (0, 1)]
    shared_do = [sum(F(1, 2) * likelihood(cue_error, 1, u) for u in (0, 1))
                 for a in (0, 1)]
    copy_effect = copy_do[1] - copy_do[0]
    shared_effect = shared_do[1] - shared_do[0]
    assert tv == 0 and agreement == F(41, 50)
    assert copy_effect == F(16, 25) and shared_effect == 0
    for p in pairs:
        print(f'{p}: copying={copying[p]}, shared cue={shared[p]}')
    print(f'Observational total variation distance: {tv} (exact)')
    print(f'Lagged turn-prediction accuracy in both models: {float(agreement):.0%} (chance: 50%)')
    print(f'Interventional effect on B: copying={100 * copy_effect} pp, shared cue={100 * shared_effect} pp')
    print('Independent repetitions of the same pair law give identical observed trajectory laws.')


if __name__ == '__main__':
    main()
