from fractions import Fraction


def scores(rows, column):
    pooled = Fraction(sum(row[column] for row in rows), sum(row[0] for row in rows))
    equal_weight = sum(Fraction(row[column], row[0]) for row in rows) / len(rows)
    return pooled, equal_weight


# Each row contains shared case count, baseline successes, candidate successes.
# These are deterministic simulated outcomes, not observed social-work results.
rows = [(1000, 800, 990)] + [(10, 8, 5)] * 11
assert len(rows) == 12
assert all(0 <= b <= n and 0 <= c <= n for n, b, c in rows)
base_pooled, base_equal = scores(rows, 1)
cand_pooled, cand_equal = scores(rows, 2)
regressions = sum(c < b for n, b, c in rows)
assert cand_pooled > base_pooled
assert cand_equal < base_equal
assert regressions == 11
print(f'Pooled success: baseline {base_pooled:.4%}, candidate {cand_pooled:.4%}')
print(f'Equal-weight challenge success: baseline {base_equal:.4%}, candidate {cand_equal:.4%}')
print(f'Challenges with regressions: {regressions}/{len(rows)} (each from 80% to 50%)')
print('Same outcomes and baseline: PASS under pooled scoring, FAIL under equal-weight scoring.')
