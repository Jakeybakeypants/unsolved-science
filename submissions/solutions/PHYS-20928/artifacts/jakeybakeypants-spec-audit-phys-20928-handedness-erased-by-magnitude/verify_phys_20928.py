from fractions import Fraction


LIMIT = 10
STEPS = 1000


def symmetric_endpoint_counts():
    counts = {0: 1}
    for _ in range(STEPS):
        next_counts = {}
        for state, count in counts.items():
            if abs(state) == LIMIT:
                next_counts[state] = next_counts.get(state, 0) + 2 * count
                continue
            for step in (-1, 1):
                target = state + step
                next_counts[target] = next_counts.get(target, 0) + count
        counts = next_counts
    return counts


def main():
    reference = symmetric_endpoint_counts()
    folded = {}
    for state, count in reference.items():
        folded[abs(state)] = folded.get(abs(state), 0) + count

    total = 2 ** STEPS
    assert sum(reference.values()) == sum(folded.values()) == total
    assert all(reference[state] == reference[-state] for state in reference)
    assert all(folded.get(state, 0) == sum(count for x, count in reference.items() if abs(x) == state) for state in range(LIMIT + 1))

    # Pair each reference endpoint x with a candidate endpoint abs(x).
    magnitude_mse = Fraction(sum(count * (abs(abs(x)) - abs(x)) ** 2 for x, count in reference.items()), total * LIMIT ** 2)
    racemic_mse = Fraction(sum(count * x ** 2 for x, count in reference.items()), total * LIMIT ** 2)
    reference_mean = Fraction(sum(state * count for state, count in reference.items()), total * LIMIT)
    folded_mean = Fraction(sum(state * count for state, count in folded.items()), total * LIMIT)
    signed_tv = Fraction(sum(abs(reference.get(state, 0) - folded.get(state, 0)) for state in range(-LIMIT, LIMIT + 1)), 2 * total)
    reference_negative = Fraction(sum(count for state, count in reference.items() if state < 0), total)
    folded_negative = Fraction(sum(count for state, count in folded.items() if state < 0), total)

    assert magnitude_mse == 0 < racemic_mse
    assert reference_mean == 0 and folded_mean > Fraction(9, 10)
    assert signed_tv == reference_negative and signed_tv > Fraction(45, 100)
    assert folded_negative == 0
    print(f'Endpoint magnitude MSE: folded={float(magnitude_mse):.9f}, racemic baseline={float(racemic_mse):.9f}')
    print(f'Mean signed excess: reference={float(reference_mean):.9f}, folded={float(folded_mean):.9f}')
    print(f'Probability of negative excess: reference={float(reference_negative):.9f}, folded={float(folded_negative):.9f}')
    print(f'Total variation distance between signed endpoint laws: {float(signed_tv):.9f}')


if __name__ == '__main__':
    main()
