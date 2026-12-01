from fractions import Fraction


def pooled_share(rows):
    return Fraction(sum(a for a, b in rows), sum(a + b for a, b in rows))


def equal_community_share(rows):
    return sum(Fraction(a, a + b) for a, b in rows) / len(rows)


def winner(a_share):
    half = Fraction(1, 2)
    return 'A' if a_share > half else 'B' if a_share < half else 'tie'


def ballots(k):
    return ((6 * k, 4 * k), (2, 8), (2, 8))


rows = ballots(10)
pooled = pooled_share(rows)
community = equal_community_share(rows)
assert (pooled, 1 - pooled) == (Fraction(8, 15), Fraction(7, 15))
assert (community, 1 - community) == (Fraction(1, 3), Fraction(2, 3))
assert winner(pooled) == 'A' and winner(community) == 'B'
print(f'Identical input, per-community counts (A, B): {rows}')
print(f'One vote per respondent: A={pooled}, B={1 - pooled}; winner A')
print(f'Equal weight per community: A={community}, B={1 - community}; winner B')

for k in (1, 5, 6, 7, 10):
    rows = ballots(k)
    a_minus_b = sum(a - b for a, b in rows)
    pooled = pooled_share(rows)
    community = equal_community_share(rows)
    assert a_minus_b == 2 * k - 12
    assert winner(pooled) == ('B' if k < 6 else 'tie' if k == 6 else 'A')
    assert community == Fraction(1, 3)
    print(f'First-community weight x{k}: pooled A-B votes={a_minus_b:+d}, pooled winner={winner(pooled)}, equal-community winner={winner(community)}')

print('Exact arithmetic certifies opposite winners on the same input. This tests the written specification, not a deployed adapter.')
