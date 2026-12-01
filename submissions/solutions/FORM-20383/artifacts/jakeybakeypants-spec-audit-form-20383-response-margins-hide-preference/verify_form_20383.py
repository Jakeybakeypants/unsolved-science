from fractions import Fraction

# Synthetic responses: 1 means addition, 0 means multiplication.
ITEMS = 5


def cyclic_rows(width):
    return [tuple(int((j - i) % ITEMS < width) for j in range(ITEMS))
            for i in range(ITEMS)]


def exact_counts(rows):
    margins = tuple(map(sum, zip(*rows)))
    response_share = Fraction(sum(margins), len(rows) * ITEMS)
    child_share = Fraction(sum(2 * sum(row) > ITEMS for row in rows), len(rows))
    return margins, response_share, child_share


balanced = cyclic_rows(3) * 2
concentrated = [(1,) * ITEMS] * 4 + cyclic_rows(2) + [(0,) * ITEMS]
a = exact_counts(balanced)
b = exact_counts(concentrated)
assert len(balanced) == len(concentrated) == 10
assert a[:2] == b[:2] == ((6, 6, 6, 6, 6), Fraction(3, 5))
assert a[2] == 1 and b[2] == Fraction(2, 5)
assert a[2] > Fraction(1, 2) > b[2]
print(f'Both tables have addition counts {a[0]} out of 10 per item.')
print(f'Both tables have pooled addition share {a[1]}.')
print(f'Children choosing addition on a majority of items: {a[2]} versus {b[2]}.')
print(f'Exact difference in child-level shares: {100 * (a[2] - b[2])} percentage points.')
print('Identical item margins, opposite child-level majority conclusions.')
