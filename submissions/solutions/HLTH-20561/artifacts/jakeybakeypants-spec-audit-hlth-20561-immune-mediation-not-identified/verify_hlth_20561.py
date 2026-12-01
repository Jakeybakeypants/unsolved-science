from fractions import Fraction as F
from itertools import product


def outcome(world, a, u, e, m):
    if world == 'mediated':
        return m ^ e
    return a ^ u ^ e


rows = [
    (a, u, e, F(1, 2) * (F(1, 5) if u else F(4, 5))
     * (F(1, 10) if e else F(9, 10)))
    for a, u, e in product((0, 1), repeat=3)
]


def audit(world):
    joint = {}
    for a, u, e, w in rows:
        m = a ^ u
        y = outcome(world, a, u, e, m)
        key = (a, m, y)
        joint[key] = joint.get(key, F(0)) + w
    baseline = sum(w * (y - (F(37, 50) if a else F(13, 50))) ** 2
                   for (a, m, y), w in joint.items())
    marker_score = sum(w * (y - (F(9, 10) if m else F(1, 10))) ** 2
                       for (a, m, y), w in joint.items())
    total = sum(2 * w * y * (2 * a - 1) for (a, m, y), w in joint.items())
    marker_effect = sum(2 * w * (outcome(world, a, u, e, 1)
                                  - outcome(world, a, u, e, 0))
                        for a, u, e, w in rows if a == 0)
    return joint, baseline, marker_score, total, marker_effect


def main():
    left = audit('mediated')
    right = audit('nonmediated')
    assert left[0] == right[0] and len(left[0]) == 8
    assert all(w > 0 for w in left[0].values())
    assert left[1:4] == right[1:4] == (F(481, 2500), F(9, 100), F(12, 25))
    assert (left[4], right[4]) == (F(4, 5), F(0))
    print('All 8 observable joint probabilities match exactly and are positive.')
    for name, result in [('mediated', left), ('nonmediated', right)]:
        _, baseline, score, total, effect = result
        print(f'{name}: illustrative baseline Brier={float(baseline):.4f}; '
              f'marker Brier={float(score):.4f}; improvement={float(baseline-score):.4f}; '
              f'total treatment effect={float(total):.2f}; '
              f'controlled marker effect at A=0={float(effect):.2f}')


if __name__ == '__main__':
    main()
