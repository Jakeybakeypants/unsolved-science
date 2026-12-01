from collections import Counter
from itertools import combinations

rows = tuple((label, frozenset(attrs)) for label, group in (('+', ('ad', 'ab', 'bc', 'cd')), ('-', ('eh', 'ef', 'fg', 'gh'))) for attrs in group)
query = frozenset('ae')
candidates = set()
for (left_label, left), (right_label, right) in combinations(rows, 2):
    if left_label != right_label:
        continue
    common = left & right
    if common and not any(common <= row for label, row in rows if label != left_label):
        candidates.add((left_label, ''.join(sorted(common))))
pool = sorted(candidates)
assert len(pool) == 8
assert all(sum(set(attrs) <= row for _, row in rows) == 2 for _, attrs in pool)
assert all(query != row for _, row in rows)

def predict(basis, row):
    votes = {label for label, attrs in basis if set(attrs) <= row}
    if len(votes) == 2:
        return 'conflict'
    return next(iter(votes)) if votes else 'abstain'

for size in range(len(pool) + 1):
    fits = [basis for basis in combinations(pool, size) if all(predict(basis, row) == label for label, row in rows)]
    print(f'Basis size {size}: {len(fits)} exact training fits')
    if fits:
        break

outcomes = Counter(predict(basis, query) for basis in fits)
assert size == 4 and len(fits) == 4
assert outcomes == {'+': 1, '-': 1, 'conflict': 1, 'abstain': 1}
for basis in fits:
    correct = sum(predict(basis, row) == label for label, row in rows)
    print(f'{basis}: {correct}/{len(rows)} training correct; unseen query ae: {predict(basis, query)}')
print('Four globally minimum exact fits give four distinct outcomes on the same unseen query.')
