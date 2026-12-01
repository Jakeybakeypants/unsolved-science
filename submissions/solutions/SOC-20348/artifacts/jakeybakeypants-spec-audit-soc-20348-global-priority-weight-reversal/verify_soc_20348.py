from fractions import Fraction as Q


def scores(ballots):
    rates = [Q(a, a + b) for a, b in ballots]
    pooled = Q(sum(a for a, b in ballots), sum(a + b for a, b in ballots))
    equal_region = sum(rates) / len(rates)
    return rates, pooled, equal_region


def main():
    # Synthetic ballots: each row is one region, with counts for A and B.
    ballots = [(720, 180), (5, 45), (5, 45)]
    rates, pooled, equal_region = scores(ballots)
    assert rates == [Q(4, 5), Q(1, 10), Q(1, 10)]
    assert pooled == Q(73, 100)
    assert equal_region == Q(1, 3)
    assert pooled > Q(1, 2) > equal_region

    # Since regions 2 and 3 have identical rates, only region 1's total weight matters.
    tie_weight = (Q(1, 2) - rates[1]) / (rates[0] - rates[1])
    observed_weight = Q(sum(ballots[0]), sum(a + b for a, b in ballots))
    assert Q(1, 3) < tie_weight < observed_weight
    assert scores([(100 * a, 100 * b) for a, b in ballots]) == (rates, pooled, equal_region)

    print('Synthetic regional A/B counts:', ballots)
    print(f'Equal weight per respondent: A={float(pooled):.2%}, B={float(1 - pooled):.2%}; A wins')
    print(f'Equal weight per region: A={float(equal_region):.2%}, B={float(1 - equal_region):.2%}; B wins')
    print(f'Change in A support on identical ballots: {100 * float(pooled - equal_region):.2f} percentage points')
    print(f'Tie at region 1 weight {tie_weight} ({float(tie_weight):.2%}); respondent weighting gives it {float(observed_weight):.2%}, equal-region weighting gives it {1 / 3:.2%}')
    print('Scaling every cell by 100 leaves both results unchanged.')


if __name__ == '__main__':
    main()
