from fractions import Fraction

# Each stratum has 1000 cases. Rows give (Y0, Y1, count per 100).
# Y is the expert-adjudicated presence of a novel, legally admissible argument.
positive = (((0, 0, 32), (0, 1, 36), (1, 1, 32)),) * 2
negative = (
    ((0, 0, 5), (1, 0, 20), (1, 1, 75)),
    ((0, 0, 75), (1, 0, 20), (1, 1, 5)),
)


def measure(world, assignment):
    counts = [[0, 0], [0, 0]]
    total_effect = 0
    for rows, treated_per_ten in zip(world, assignment):
        assert sum(weight for _, _, weight in rows) == 100
        assert 0 < treated_per_ten < 10
        for y0, y1, weight in rows:
            counts[0][y0] += weight * (10 - treated_per_ten)
            counts[1][y1] += weight * treated_per_ten
            total_effect += 10 * weight * (y1 - y0)
    population = sum(map(sum, counts))
    assert population == 2000
    contrast = Fraction(counts[1][1], sum(counts[1])) - Fraction(counts[0][1], sum(counts[0]))
    return counts, contrast, Fraction(total_effect, population)


p = measure(positive, (9, 1))
n = measure(negative, (9, 1))
assert p[0] == n[0] == [[680, 320], [320, 680]]
assert p[1] == n[1] == p[2] == Fraction(9, 25)
assert n[2] == Fraction(-1, 5)
assert measure(positive, (5, 5))[1] == p[2]
assert measure(negative, (5, 5))[1] == n[2]
print('Identical adjudicated counts in both worlds, rows by method and columns by outcome:', p[0])
print(f'Observed method advantage in both worlds: {100 * float(p[1]):+.0f} percentage points')
print(f'True effect on the same target cases: {100 * float(p[2]):+.0f} versus {100 * float(n[2]):+.0f} percentage points')
print('Balanced random assignment within each stratum recovers the distinct effects.')