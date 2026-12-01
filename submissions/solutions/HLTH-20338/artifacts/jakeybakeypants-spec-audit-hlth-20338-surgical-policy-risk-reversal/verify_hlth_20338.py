from fractions import Fraction


def make_world(event_counts):
    return tuple(
        (stratum, int(rank < counts[0]), int(rank < counts[1]))
        for stratum, counts in enumerate(event_counts)
        for rank in range(100)
    )


def historical_records(world):
    return tuple((stratum, stratum, outcomes[stratum])
                 for stratum, *outcomes in world)


def brier_score(records, predicted_risk):
    return sum((outcome - predicted_risk) ** 2
               for _, _, outcome in records) / len(records)


def policy_risk(world, action_for_stratum):
    return Fraction(sum(outcomes[action_for_stratum[stratum]]
                        for stratum, *outcomes in world), len(world))


def main():
    worlds = {
        'A': make_world(((10, 2), (30, 10))),
        'B': make_world(((10, 30), (2, 10))),
    }
    records_a = historical_records(worlds['A'])
    records_b = historical_records(worlds['B'])
    assert records_a == records_b
    print(f'Identical historical records: {len(records_a)}')
    for name, world in worlds.items():
        records = historical_records(world)
        baseline_score = brier_score(records, Fraction(1, 5))
        candidate_score = brier_score(records, Fraction(1, 10))
        historical_risk = policy_risk(world, (0, 1))
        candidate_risk = policy_risk(world, (1, 1))
        alternative_risk = policy_risk(world, (0, 0))
        assert (baseline_score, candidate_score) == (Fraction(1, 10), Fraction(9, 100))
        assert historical_risk == Fraction(1, 10)
        expected = (Fraction(3, 50), Fraction(1, 5))
        if name == 'B':
            expected = expected[::-1]
        assert (candidate_risk, alternative_risk) == expected
        difference = 100 * (candidate_risk - historical_risk)
        print(f'World {name}: retrospective Brier {float(baseline_score):.2f} -> '
              f'{float(candidate_score):.2f}; historical event risk '
              f'{float(historical_risk):.0%}; candidate policy event risk '
              f'{float(candidate_risk):.0%} ({float(difference):+.0f} percentage points); '
              f'always-action-0 event risk {float(alternative_risk):.0%}')


if __name__ == '__main__':
    main()
