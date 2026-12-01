from math import sqrt

# Per cohort and enrollment arm: counts for each pair of potential outcomes.
# A=1 means enrolled. Y=1 means homeless at 12 months.
# Each pair is (Y if not enrolled, Y if enrolled).
helps = {
    0: {(1, 1): 25, (1, 0): 25, (0, 0): 50},
    1: {(1, 1): 25, (1, 0): 25, (0, 0): 50},
}
harms = {
    0: {(1, 1): 50, (0, 1): 20, (0, 0): 30},
    1: {(1, 1): 15, (0, 1): 10, (0, 0): 75},
}


def observed(world):
    return sorted((cohort, arm, pair[arm])
                  for cohort in ('screening', 'replication')
                  for arm, counts in world.items()
                  for pair, count in counts.items()
                  for _ in range(count))


def causal_effect(world):
    totals = [(pair[1] - pair[0], count)
              for counts in world.values() for pair, count in counts.items()]
    return sum(effect * count for effect, count in totals) / sum(
        count for _, count in totals)


def main():
    rows = observed(helps)
    assert rows == observed(harms)
    print(f'Identical observed cohort, enrollment, and outcome rows: {len(rows)}')
    for cohort in ('screening', 'replication'):
        rates = []
        variance = 0.0
        for arm in (0, 1):
            outcomes = [y for c, a, y in rows if c == cohort and a == arm]
            assert len(outcomes) == 100
            p = sum(outcomes) / len(outcomes)
            rates.append(p)
            variance += p * (1 - p) / len(outcomes)
        assert rates == [0.50, 0.25]
        difference = rates[1] - rates[0]
        half_width = 1.96 * sqrt(variance)
        assert difference + half_width < 0
        print(f'{cohort}: enrolled={rates[1]:.1%}, not enrolled={rates[0]:.1%}; '
              f'observed difference={100 * difference:+.1f} pp; nominal Wald '
              f'95% CI [{100 * (difference - half_width):+.1f}, '
              f'{100 * (difference + half_width):+.1f}] pp')
    benefit = causal_effect(helps)
    harm = causal_effect(harms)
    assert (benefit, harm) == (-0.25, 0.15)
    print(f'True causal risk differences: {100 * benefit:+.1f} versus '
          f'{100 * harm:+.1f} pp; same observations, opposite policy conclusions')


if __name__ == '__main__':
    main()
