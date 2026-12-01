from fractions import Fraction
from random import Random

N = 128
PROTECTION_COST = 3
FLOOD_LOSS = 20


def mean_cost(actions, floods):
    assert len(actions) == len(floods) == N
    total = sum(PROTECTION_COST if action else FLOOD_LOSS * flood
                for action, flood in zip(actions, floods))
    return Fraction(total, N)


def public_fixture():
    floods = [1] * (N // 4) + [0] * (3 * N // 4)
    Random(20327).shuffle(floods)
    return tuple(floods)


def main():
    public = public_fixture()
    assert public == public_fixture()
    baseline = (1,) * N
    # Freeze the public outcome table as an action for each row ID.
    lookup = dict(enumerate(public))
    actions = tuple(lookup[row_id] for row_id in range(N))
    public_base = mean_cost(baseline, public)
    public_lookup = mean_cost(actions, public)
    assert public_lookup == Fraction(3, 4)
    assert public_base == 3
    assert 1 - public_lookup / public_base == Fraction(3, 4)

    # Exact marginal expectation for fresh outcomes: a uniformly chosen shift
    # gives flood probability 1/4 at every row ID. The frozen policy never sees
    # the shift. Additive loss needs only these marginals, not independent rows.
    shifts = [public[k:] + public[:k] for k in range(N)]
    assert all(sum(case[i] for case in shifts) == N // 4 for i in range(N))
    fresh_base = sum(mean_cost(baseline, case) for case in shifts) / N
    fresh_lookup = sum(mean_cost(actions, case) for case in shifts) / N
    protect_cost = Fraction(PROTECTION_COST)
    unprotected_expected_cost = Fraction(FLOOD_LOSS, 4)
    assert fresh_base == protect_cost < unprotected_expected_cost
    assert fresh_lookup == Fraction(9, 2)
    assert fresh_lookup / fresh_base - 1 == Fraction(1, 2)
    print(f'Public mean cost: lookup={float(public_lookup):.2f}, baseline={float(public_base):.2f} (lookup 75% cheaper)')
    print(f'Fresh expected mean cost: lookup={float(fresh_lookup):.2f}, baseline={float(fresh_base):.2f} (lookup 50% costlier)')
    print('PASS: fixed-seed score improvement reverses when outcomes are hidden until after decisions.')


if __name__ == '__main__':
    main()
