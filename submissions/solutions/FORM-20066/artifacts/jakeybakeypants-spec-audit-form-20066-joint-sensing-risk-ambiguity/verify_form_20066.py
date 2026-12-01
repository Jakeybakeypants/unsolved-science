from fractions import Fraction
from itertools import combinations, product


def sensing_statistics(weights):
    outcomes = tuple(product((0, 1), repeat=3))
    assert set(weights).issubset(outcomes)
    assert all(weight >= 0 for weight in weights.values())
    total = sum(weights.values())
    assert total == 20
    probabilities = {outcome: Fraction(weights.get(outcome, 0), total) for outcome in outcomes}
    marginals = {}
    for size in (1, 2):
        for sensors in combinations(range(3), size):
            marginals[sensors] = {
                bits: sum(probability for outcome, probability in probabilities.items()
                          if tuple(outcome[sensor] for sensor in sensors) == bits)
                for bits in product((0, 1), repeat=size)
            }
    return marginals, probabilities[(1, 1, 1)]


def main():
    # Condition on an occupied channel. A one means that the sensor missed occupancy.
    first = {(0, 0, 0): 17, (0, 1, 1): 1, (1, 0, 1): 1, (1, 1, 0): 1}
    second = {(0, 0, 0): 16, (0, 0, 1): 1, (0, 1, 0): 1, (1, 0, 0): 1, (1, 1, 1): 1}
    first_marginals, first_risk = sensing_statistics(first)
    second_marginals, second_risk = sensing_statistics(second)
    assert first_marginals == second_marginals
    local_miss = first_marginals[(0,)][(1,)]
    pair_miss = first_marginals[(0, 1)][(1, 1)]
    # Three misses imply a miss by every pair, giving a tight upper bound.
    upper_bound = min(first_marginals[pair][(1, 1)] for pair in combinations(range(3), 2))
    # Transmit only if all sensors report idle. The threshold is illustrative.
    threshold = Fraction(1, 100)
    assert local_miss == Fraction(1, 10)
    assert pair_miss == Fraction(1, 20)
    assert first_risk == 0 and second_risk == upper_bound == Fraction(1, 20)
    assert first_risk <= threshold < second_risk
    print('All six one- and two-sensor distributions match exactly.')
    print(f'Individual miss probability = {local_miss}; pairwise simultaneous miss probability = {pair_miss}.')
    print(f'Occupied-channel transmission probability = {first_risk} in model A and {second_risk} in model B.')
    print(f'At the illustrative limit of {threshold}, model A passes and model B exceeds the limit by {second_risk / threshold} times in total.')
    print(f'Tight worst-case probability given the shared marginals = {upper_bound}.')


if __name__ == '__main__':
    main()
