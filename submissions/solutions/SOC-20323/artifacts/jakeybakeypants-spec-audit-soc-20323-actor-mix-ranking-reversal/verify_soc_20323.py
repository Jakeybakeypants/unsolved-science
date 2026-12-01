from collections import Counter
from fractions import Fraction


def make_world(mixed_successes_in_homogeneous_stratum):
    rows = []
    for unit in range(20):
        historical_arm = int(unit >= 10)
        rank = unit % 10
        y_homogeneous = int(rank < 7)
        mixed_threshold = 9 if historical_arm else mixed_successes_in_homogeneous_stratum
        y_mixed = int(rank < mixed_threshold)
        rows.append((historical_arm, y_homogeneous, y_mixed))
    return rows


def observed_log(rows):
    return [(arm, (y_homogeneous, y_mixed)[arm])
            for arm, y_homogeneous, y_mixed in rows]


def observed_rate(log, arm):
    outcomes = [outcome for assigned, outcome in log if assigned == arm]
    return Fraction(sum(outcomes), len(outcomes))


def policy_rate(rows, arm):
    return Fraction(sum(row[1 + arm] for row in rows), len(rows))


def points(value):
    return f'{float(100 * value):+.1f} percentage points'


def main():
    favorable = make_world(9)
    unfavorable = make_world(0)
    log = observed_log(favorable)
    assert log == observed_log(unfavorable)
    assert Counter(arm for arm, outcome in log) == {0: 10, 1: 10}
    baseline = policy_rate(favorable, 0)
    assert baseline == policy_rate(unfavorable, 0) == Fraction(7, 10)
    assert observed_rate(log, 0) == baseline
    apparent = observed_rate(log, 1) - baseline
    true_lifts = [policy_rate(rows, 1) - baseline for rows in (favorable, unfavorable)]
    assert apparent == Fraction(1, 5)
    assert true_lifts == [Fraction(1, 5), Fraction(-1, 4)]
    print('Exact enumeration: 20 equally weighted units, 10 logged per arm')
    print('The full historical logs are identical in the two worlds')
    print(f'True homogeneous baseline in both worlds: {float(baseline):.1%}')
    print(f'Logged mixed-policy success: {float(observed_rate(log, 1)):.1%}')
    print(f'Apparent mixed-policy lift against the validated baseline: {points(apparent)}')
    for name, rows, lift in zip(('A', 'B'), (favorable, unfavorable), true_lifts):
        print(f'World {name}: true mixed success {float(policy_rate(rows, 1)):.1%}; true lift {points(lift)}')
    print('The same positive benchmark lift is consistent with opposite policy rankings')


if __name__ == '__main__':
    main()
