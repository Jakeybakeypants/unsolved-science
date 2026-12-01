from math import comb


def observed(records):
    return tuple((t, y1 if t else y0) for t, y0, y1 in records)


def effect_count(records):
    return sum(y1 - y0 for _, y0, y1 in records)


def main():
    # Each row gives cohort size, training status, and observed outcome.
    groups = [(40, 1, 1), (10, 1, 0), (10, 0, 1), (40, 0, 0)]
    positive = []
    negative = []
    for count, t, y in groups:
        positive.extend([(t, 0 if t else y, y if t else 1)] * count)
        negative.extend([(t, 1 if t else y, y if t else 0)] * count)
    dossier = observed(positive)
    assert dossier == observed(negative)
    n = len(dossier)
    treated = [y for t, y in dossier if t]
    untreated = [y for t, y in dossier if not t]
    gap = sum(treated) / len(treated) - sum(untreated) / len(untreated)
    # Two-sided Fisher exact test for this table's balanced margins.
    assert len(treated) == len(untreated) == sum(treated) + sum(untreated) == 50
    weights = [comb(50, k) * comb(50, 50 - k) for k in range(51)]
    p = sum(w for w in weights if w <= weights[sum(treated)]) / comb(100, 50)
    # Enumerate all possible sums of the two sets of missing outcomes.
    fixed = sum(treated) - sum(untreated)
    feasible = {fixed + a - b for a in range(51) for b in range(51)}
    lo, hi = min(feasible), max(feasible)
    assert (lo, hi) == (-20, 80)
    assert (effect_count(negative), effect_count(positive)) == (lo, hi)
    assert p < 1e-8
    print(f'Identical observed dossiers: trained {sum(treated)}/50, untrained {sum(untreated)}/50')
    print(f'Observed risk difference: {gap:+.2f}; Fisher exact p: {p:.3g}')
    print(f'Compatible causal effects: {lo / n:+.2f} and {hi / n:+.2f}')
    print(f'Sharp no-assumption bounds on cohort average causal effect: [{lo / n:+.2f}, {hi / n:+.2f}]')


if __name__ == '__main__':
    main()
