from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb


def observed_logs(history):
    return tuple(
        tuple(event for event in history if event[0] == recorder)
        for recorder in ('A', 'B')
    )


def main():
    # Both recorders store the same coarse timestamp for every event.
    # Each recorder separately retains the order of its own events.
    count = 8
    logs = tuple(
        tuple((recorder, sequence, 0) for sequence in range(1, count + 1))
        for recorder in ('A', 'B')
    )
    outcomes = Counter()
    witnesses = {}
    for positions in combinations(range(2 * count), count):
        a_positions = set(positions)
        a_events, b_events = map(iter, logs)
        history = tuple(
            next(a_events) if index in a_positions else next(b_events)
            for index in range(2 * count)
        )
        assert observed_logs(history) == logs
        first = history[0][0]
        outcomes[first] += 1
        witnesses.setdefault(first, history)

    total = sum(outcomes.values())
    assert total == comb(2 * count, count) == 12870
    assert outcomes['A'] == outcomes['B'] == 6435
    recovered = witnesses['A']
    record_mismatches = sum(
        actual != expected
        for actual_log, expected_log in zip(observed_logs(recovered), logs)
        for actual, expected in zip(actual_log, expected_log)
    )
    assert record_mismatches == 0
    assert recovered[0][0] != witnesses['B'][0][0]
    accuracy = Fraction(max(outcomes.values()), total)
    print(f'Histories consistent with exactly the same logs = {total}')
    print(f'A first = {outcomes["A"]}, B first = {outcomes["B"]}')
    print(f'Record mismatches for an A-first reconstruction = {record_mismatches}')
    print('An observationally identical B-first history reverses that conclusion.')
    print(f'Best first-recorder accuracy under uniform weighting = {accuracy}')


if __name__ == '__main__':
    main()
