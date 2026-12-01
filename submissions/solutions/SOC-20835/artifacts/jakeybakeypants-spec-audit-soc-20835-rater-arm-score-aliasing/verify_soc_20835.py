from fractions import Fraction


def mean(values):
    return Fraction(sum(values), len(values))


def trial(effect, rater_offset):
    recorded = []
    rubric_scores = []
    for pair in range(100):
        baseline = 35 + pair % 20
        for arm in (0, 1):
            rubric_score = baseline + arm * effect
            rater_pool = arm
            reported_score = rubric_score + rater_pool * rater_offset
            assert 0 <= rubric_score <= 100
            assert 0 <= reported_score <= 100
            recorded.append((pair, arm, rater_pool, baseline, reported_score))
            rubric_scores.append(rubric_score)
    return recorded, rubric_scores


def paired_gaps(values):
    return [values[i + 1] - values[i] for i in range(0, len(values), 2)]


rows_a, scores_a = trial(10, 0)
rows_b, scores_b = trial(-10, 20)
assert rows_a == rows_b
assert all(arm == pool for _, arm, pool, _, _ in rows_a)
reported_gaps = paired_gaps([row[-1] for row in rows_a])
assert set(reported_gaps) == {10}
gap_a = mean(paired_gaps(scores_a))
gap_b = mean(paired_gaps(scores_b))
assert (gap_a, gap_b) == (10, -10)
p_value = Fraction(2, 2 ** len(reported_gaps))
print(f'Identical complete numeric trial records: {len(rows_a)} students')
print(f'Reported paired score advantage: {mean(reported_gaps)} points')
print(f'Exact two-sided paired randomization p-value for the sharp null on reported scores: {float(p_value):.3g}')
print(f'Common-rubric effect: world A {gap_a:+}, world B {gap_b:+}' if False else f'Common-rubric effect: world A {gap_a} points, world B {gap_b} points')
print('Arm and rater-pool indicators are identical, so the two effects cannot be estimated separately from these records.')
