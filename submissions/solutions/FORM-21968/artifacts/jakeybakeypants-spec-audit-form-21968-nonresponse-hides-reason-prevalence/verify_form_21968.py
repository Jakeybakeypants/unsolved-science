from fractions import Fraction as F


def make_world(yes_among_missing):
    return [(True, 1)] * 160 + [(True, 0)] * 40 + [(False, 1)] * yes_among_missing + [(False, 0)] * (800 - yes_among_missing)


def observe(world):
    return [(answered, reason if answered else None) for answered, reason in world]


def prevalence(world):
    return F(sum(reason for answered, reason in world), len(world))


def brier(prediction, labels):
    return sum((prediction - label) ** 2 for label in labels) / len(labels)


def main():
    low = make_world(40)
    high = make_world(640)
    observed = observe(low)
    assert observed == observe(high)
    labels = [reason for answered, reason in observed if answered]
    baseline = brier(F(1, 2), labels)
    candidate = brier(F(4, 5), labels)
    p_low, p_high = prevalence(low), prevalence(high)
    error_bound = (p_high - p_low) / 2
    missing = len(observed) - len(labels)
    lower = F(sum(labels), len(observed))
    upper = F(sum(labels) + missing, len(observed))
    assert (baseline, candidate) == (F(1, 4), F(4, 25))
    assert (p_low, p_high, error_bound) == (F(1, 5), F(4, 5), F(3, 10))
    assert F(4, 5) - p_low == F(3, 5)
    print(f'Identical observed records: {len(observed)}; coded answers: {len(labels)}')
    print(f'Illustrative answered-item Brier score: baseline {float(baseline):.2f}, candidate {float(candidate):.2f} (lower is better)')
    print(f'Actual prevalence among all eligible nonvoters: {p_low:.0%} versus {p_high:.0%}')
    print(f'Using the candidate probability as prevalence: {F(4, 5) - p_low:.0%} absolute error in the low world')
    print(f'Any common point estimate has worst-case absolute error of at least {error_bound:.0%} across this pair')
    print(f'Sharp prevalence bounds without assumptions on missing items: [{lower:.0%}, {upper:.0%}]')


if __name__ == '__main__':
    main()
