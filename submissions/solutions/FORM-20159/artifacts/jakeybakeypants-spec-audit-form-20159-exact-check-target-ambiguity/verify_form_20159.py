from collections import Counter
from fractions import Fraction
from itertools import combinations, product


def marginal(clips, indices):
    counts = Counter(tuple(clip[i] for i in indices) for clip in clips)
    return {outcome: Fraction(count, len(clips)) for outcome, count in counts.items()}


def tv(p, q):
    return sum((abs(p.get(x, 0) - q.get(x, 0)) for x in p.keys() | q.keys()), Fraction(0)) / 2


clips = list(product((0, 1), repeat=3))
reference = [clip for clip in clips if sum(clip) % 2 == 0]
wrong = [clip for clip in clips if sum(clip) % 2 == 1]
indices = (0, 1, 2)
proper_subsets = [subset for size in (1, 2) for subset in combinations(indices, size)]

for name, candidate in [('reference', reference), ('wrong', wrong)]:
    distances = [tv(marginal(reference, s), marginal(candidate, s)) for s in proper_subsets]
    marginal_error = max(distances)
    joint_error = tv(marginal(reference, indices), marginal(candidate, indices))
    violation_rate = Fraction(sum(sum(clip) % 2 for clip in candidate), len(candidate))
    print(f'{name}: {distances.count(0)}/6 proper marginals match exactly; max marginal TV={marginal_error}; full clip TV={joint_error}; temporal rule violation rate={violation_rate}')
    print(f'  Exact marginal-equality check: {"PASS" if marginal_error == 0 else "FAIL"}')
    print(f'  Exact full-clip equality check: {"PASS" if joint_error == 0 else "FAIL"}')
    expected = Fraction(int(name == 'wrong'))
    assert marginal_error == 0 and joint_error == violation_rate == expected
