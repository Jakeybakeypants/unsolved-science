from fractions import Fraction
from math import comb


def observe(labels, responded):
    return tuple((i, label if replied else None)
                 for i, (label, replied) in enumerate(zip(labels, responded)))


def main():
    # All 100 frame members were invited. A label records whether a member
    # would endorse the theme if interviewed under the same protocol.
    respondent_labels = (1,) * 42 + (0,) * 18
    responded = (True,) * 60 + (False,) * 40
    low_world = respondent_labels + (0,) * 40
    high_world = respondent_labels + (1,) * 40
    observed = observe(low_world, responded)
    assert observed == observe(high_world, responded)

    n = len(observed)
    observed_labels = tuple(label for _, label in observed if label is not None)
    r = len(observed_labels)
    y = sum(observed_labels)
    missing = n - r
    compatible = []
    for k in range(missing + 1):
        labels = respondent_labels + (1,) * k + (0,) * (missing - k)
        assert observe(labels, responded) == observed
        compatible.append(Fraction(sum(labels), n))

    # Exact calculation under an iid fair-draw null, not a valid population
    # test under unrestricted nonresponse.
    iid_tail = Fraction(sum(comb(r, k) for k in range(y, r + 1)), 2 ** r)
    assert iid_tail < Fraction(1, 100)
    assert len(set(compatible)) == 41
    assert compatible[0] == Fraction(42, 100) < Fraction(1, 2)
    assert compatible[-1] == Fraction(82, 100) > Fraction(1, 2)

    print(f'Identical observed records: {n} invitations, {r} replies, {y} endorsements')
    print(f'Exact respondent endorsement: {Fraction(y, r)}')
    print(f'Exact iid fair-draw tail: {iid_tail} (below 1/100)')
    print(f'Sharp frame endorsement bounds: {compatible[0]} to {compatible[-1]}')
    print(f'{len(compatible)} compatible rates; opposite majority conclusions fit the same records')


if __name__ == '__main__':
    main()
