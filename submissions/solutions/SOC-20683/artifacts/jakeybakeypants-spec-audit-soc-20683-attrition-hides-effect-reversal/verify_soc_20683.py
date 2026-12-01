from fractions import Fraction
from random import Random

N = 1000
FOLLOWED = 800
PASS_COUNT = (360, 440)


def outcome(pair, arm, missing_success_arm):
    if pair < FOLLOWED:
        return int(pair < PASS_COUNT[arm])
    return int(arm == missing_success_arm)


def trial(missing_success_arm):
    rng = Random(20683)
    rows = []
    for pair in range(N):
        first_arm = rng.randrange(2)
        for member in range(2):
            arm = first_arm ^ member
            observed = outcome(pair, arm, missing_success_arm) if pair < FOLLOWED else None
            rows.append((pair, member, arm, observed))
    ate = Fraction(sum(outcome(pair, 1, missing_success_arm) - outcome(pair, 0, missing_success_arm) for pair in range(N)), N)
    return rows, ate


def pp(rate):
    return f'{float(100 * rate):+.1f} pp'


def main():
    positive_rows, positive_ate = trial(1)
    negative_rows, negative_ate = trial(0)
    assert positive_rows == negative_rows
    successes, observed, missing = [], [], []
    for arm in range(2):
        outcomes = [value for _, _, assigned, value in positive_rows if assigned == arm]
        successes.append(outcomes.count(1))
        missing.append(outcomes.count(None))
        observed.append(len(outcomes) - missing[-1])
        assert len(outcomes) == N
        print(f'Arm {arm}: {successes[-1]} successes among {observed[-1]} observed, {missing[-1]} missing')
    complete_case = Fraction(successes[1], observed[1]) - Fraction(successes[0], observed[0])
    lower = Fraction(successes[1] - successes[0] - missing[0], N)
    upper = Fraction(successes[1] + missing[1] - successes[0], N)
    assert (complete_case, lower, upper) == (Fraction(1, 10), Fraction(-3, 25), Fraction(7, 25))
    assert (negative_ate, positive_ate) == (lower, upper)
    print(f'Identical observable records in both worlds: {len(positive_rows)}')
    print(f'Complete-case advantage in both worlds: {pp(complete_case)}')
    print(f'True all-learner causal effects: {pp(negative_ate)} and {pp(positive_ate)}')
    print(f'Sharp bounds in this construction: [{pp(lower)}, {pp(upper)}]')


if __name__ == '__main__':
    main()
