from fractions import Fraction

# Columns are potential binary outcomes under regimens A and B: 00, 01, 10, 11.
# Rows are the groups that actually received A and B, respectively.
RESPONSE_TYPES = ((0, 0), (0, 1), (1, 0), (1, 1))
WORLD_A = ((15, 5, 65, 15), (35, 5, 5, 55))
WORLD_B = ((5, 15, 5, 75), (35, 55, 5, 5))


def observed_counts(world):
    return tuple(
        tuple(sum(count for count, outcomes in zip(row, RESPONSE_TYPES)
                  if outcomes[arm] == value) for value in (0, 1))
        for arm, row in enumerate(world)
    )


def policy_value(world, arm):
    total = sum(map(sum, world))
    successes = sum(count * outcomes[arm] for row in world
                    for count, outcomes in zip(row, RESPONSE_TYPES))
    return Fraction(successes, total)


def main():
    assert all(count > 0 for world in (WORLD_A, WORLD_B)
               for row in world for count in row)
    observed = observed_counts(WORLD_A)
    assert observed == observed_counts(WORLD_B) == ((20, 80), (40, 60))
    print('Identical observed (failure, success) counts by regimen:', observed)
    proxy = Fraction(observed[0][1], sum(observed[0])) - Fraction(observed[1][1], sum(observed[1]))
    assert proxy == Fraction(1, 5)
    print(f'Observed success-rate advantage of A over baseline B: {float(proxy):+.0%}')

    margins = []
    for label, world in (('A', WORLD_A), ('B', WORLD_B)):
        value_a = policy_value(world, 0)
        value_b = policy_value(world, 1)
        margin = value_a - value_b
        margins.append(margin)
        print(f'World {label}: assign everyone A = {float(value_a):.0%}, '
              f'assign everyone B = {float(value_b):.0%}, '
              f'advantage of A over B = {float(margin):+.0%}')
    assert margins == [Fraction(3, 10), Fraction(-3, 10)]


if __name__ == '__main__':
    main()
