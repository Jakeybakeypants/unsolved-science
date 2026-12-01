from fractions import Fraction


def simulate(places):
    # Two groups of 100 start with 20 and 60 successful outcomes.
    # Each program place adds one success in group A or two in group B.
    assert sum(places) == 20 and min(places) >= 0
    successes = (20 + places[0], 60 + 2 * places[1])
    assert all(0 <= count <= 100 for count in successes)
    rate_a, rate_b = (Fraction(count, 100) for count in successes)
    return Fraction(sum(successes), 200), abs(rate_b - rate_a)


baseline_rate, baseline_gap = simulate((10, 10))
candidate_rate, candidate_gap = simulate((0, 20))
assert candidate_rate - baseline_rate == Fraction(1, 20)
assert candidate_gap - baseline_gap == Fraction(3, 10)
assert candidate_rate > baseline_rate and candidate_gap > baseline_gap
print(f'Baseline: overall success {baseline_rate:.0%}, group gap {baseline_gap:.0%}')
print(f'Candidate: overall success {candidate_rate:.0%}, group gap {candidate_gap:.0%}')
print('Same program budget: aggregate score rises 5 percentage points, group gap widens 30 percentage points.')
print('The candidate passes an aggregate-only benchmark and fails a gap non-regression check.')
