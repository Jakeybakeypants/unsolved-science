from fractions import Fraction


def pooled_rate(counts):
    return Fraction(sum(passes for passes, total in counts), sum(total for passes, total in counts))


def context_rates(counts):
    return tuple(Fraction(passes, total) for passes, total in counts)


def percentage_points(change):
    return f'{float(100 * change):+.1f} pp'


def main():
    # Each pair gives inclusive judgments and total judgments for one context.
    contexts = ('workplace notices', 'dialogue')
    candidate = ((81, 90), (1, 10))
    baseline = ((10, 10), (18, 90))
    candidate_rates = context_rates(candidate)
    baseline_rates = context_rates(baseline)
    context_changes = tuple(new - old for new, old in zip(candidate_rates, baseline_rates))
    pooled_change = pooled_rate(candidate) - pooled_rate(baseline)
    weights = (Fraction(1, 2), Fraction(1, 2))
    standardized_change = sum(weight * change for weight, change in zip(weights, context_changes))

    assert sum(total for _, total in candidate) == sum(total for _, total in baseline) == 100
    assert pooled_change == Fraction(54, 100)
    assert context_changes == (Fraction(-1, 10), Fraction(-1, 10))
    assert standardized_change == Fraction(-1, 10)

    print('SOC-20806 synthetic example with the same binary endpoint and 100 judgments per method')
    print(f'Pooled inclusive rates: candidate {pooled_rate(candidate):.0%}, baseline {pooled_rate(baseline):.0%}')
    print(f'Pooled change: {percentage_points(pooled_change)}')
    for context, new, old, change in zip(contexts, candidate_rates, baseline_rates, context_changes):
        print(f'{context}: candidate {new:.0%}, baseline {old:.0%}, change {percentage_points(change)}')
    print(f'Change using the same 50/50 context weights for both methods: {percentage_points(standardized_change)}')


if __name__ == '__main__':
    main()
