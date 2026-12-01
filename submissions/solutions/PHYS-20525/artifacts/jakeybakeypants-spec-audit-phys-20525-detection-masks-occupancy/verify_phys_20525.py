from fractions import Fraction


def detection_rates(world):
    return tuple(occupancy * detectability for occupancy, detectability in world)


def expected_brier(probabilities, predictions):
    losses = [
        probability * (1 - prediction) ** 2 + (1 - probability) * prediction ** 2
        for probability, prediction in zip(probabilities, predictions, strict=True)
    ]
    return sum(losses) / len(losses)


def main():
    # Each region has independent sites, one visit per site, and no false positives.
    # Each pair gives occupancy and detectability conditional on occupancy.
    world_a = ((Fraction(4, 5), Fraction(1, 2)), (Fraction(1, 4), Fraction(4, 5)))
    world_b = ((Fraction(1, 2), Fraction(4, 5)), (Fraction(4, 5), Fraction(1, 4)))
    rates_a = detection_rates(world_a)
    rates_b = detection_rates(world_b)
    assert rates_a == rates_b == (Fraction(2, 5), Fraction(1, 5))

    # The illustrative baseline pools both equally weighted regions.
    pooled_rate = sum(rates_a) / len(rates_a)
    baseline = (pooled_rate,) * len(rates_a)
    baseline_score = expected_brier(rates_a, baseline)
    candidate_a = expected_brier(rates_a, rates_a)
    candidate_b = expected_brier(rates_b, rates_a)
    assert baseline_score - candidate_a == Fraction(1, 100)
    assert candidate_a == candidate_b

    occupancy_a = tuple(occupancy for occupancy, _ in world_a)
    occupancy_b = tuple(occupancy for occupancy, _ in world_b)
    gradient_a = occupancy_a[0] - occupancy_a[1]
    gradient_b = occupancy_b[0] - occupancy_b[1]
    assert gradient_a > 0 > gradient_b
    excess_brier = expected_brier(occupancy_b, occupancy_a) - expected_brier(occupancy_b, occupancy_b)
    assert excess_brier == Fraction(157, 800)

    print(f'Identical single-visit detection probabilities in regions 1 and 2: {float(rates_a[0]):.2f}, {float(rates_a[1]):.2f}')
    print(f'Expected detection Brier score: pooled baseline {float(baseline_score):.2f}, regional candidate {float(candidate_a):.2f} in both worlds')
    print(f'True occupancy difference, region 1 minus region 2: world A {float(gradient_a):+.2f}, world B {float(gradient_b):+.2f}')
    print(f'World A occupancy forecast evaluated in world B: excess occupancy Brier loss {float(excess_brier):.5f}')


if __name__ == '__main__':
    main()
