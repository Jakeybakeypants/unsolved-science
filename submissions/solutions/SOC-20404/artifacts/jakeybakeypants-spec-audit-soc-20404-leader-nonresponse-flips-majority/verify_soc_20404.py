from fractions import Fraction


def observed_records(world):
    return tuple((leader_id, responded, favorable if responded else None)
                 for leader_id, responded, favorable in world)


def main():
    # Synthetic census frame with a fixed survey item and complete response flags.
    respondents = tuple((i, True, i < 30) for i in range(40))
    low_world = respondents + tuple((i, False, False) for i in range(40, 100))
    high_world = respondents + tuple((i, False, True) for i in range(40, 100))
    observed = observed_records(low_world)
    assert observed == observed_records(high_world)

    population = len(observed)
    response_count = sum(responded for _, responded, _ in observed)
    favorable_count = sum(favorable is True for _, _, favorable in observed)
    respondent_share = Fraction(favorable_count, response_count)
    lower = Fraction(favorable_count, population)
    upper = Fraction(favorable_count + population - response_count, population)
    low_share = Fraction(sum(favorable for _, _, favorable in low_world), population)
    high_share = Fraction(sum(favorable for _, _, favorable in high_world), population)
    assert respondent_share == Fraction(3, 4)
    assert (low_share, high_share) == (lower, upper)
    assert lower < Fraction(1, 2) < upper

    print(f'Identical observed records for all {population} leaders in both worlds')
    print(f'Response rate: {response_count / population:.0%}')
    print(f'Favorable among respondents: {float(respondent_share):.0%}')
    print(f'Favorable among all leaders: {float(low_share):.0%} vs {float(high_share):.0%}')
    print(f'Sharp population bounds: [{float(lower):.0%}, {float(upper):.0%}]')
    print('The same review data support opposite compatible population majority outcomes')


if __name__ == '__main__':
    main()
