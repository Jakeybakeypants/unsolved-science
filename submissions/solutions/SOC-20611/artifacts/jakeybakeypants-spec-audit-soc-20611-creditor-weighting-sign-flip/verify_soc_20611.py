from fractions import Fraction

# Row: creditor ID, residence, allowed face value, payout A, payout B.
# One claim per creditor; amounts are in a single currency.
rows = [(i, 'foreign', 100, 40, 70) for i in range(1, 10)]
rows += [(10, 'foreign', 8100, 3240, 2430), (11, 'domestic', 9000, 3600, 4140)]
assert len({r[0] for r in rows}) == len(rows)
assert all(face > 0 and 0 <= a <= face and 0 <= b <= face for _, _, face, a, b in rows)
assert sum(r[3] for r in rows) == sum(r[4] for r in rows) == 7200
foreign = [r for r in rows if r[1] == 'foreign']

def creditor_mean(column):
    return sum(Fraction(r[column], r[2]) for r in foreign) / len(foreign)

def face_weighted_mean(column):
    return Fraction(sum(r[column] for r in foreign), sum(r[2] for r in foreign))

creditor = tuple(creditor_mean(c) for c in (3, 4))
face = tuple(face_weighted_mean(c) for c in (3, 4))
assert creditor == (Fraction(2, 5), Fraction(33, 50))
assert face == (Fraction(2, 5), Fraction(17, 50))
assert creditor[1] > creditor[0] and face[1] < face[0]
for label, (a, b) in [('Equal weight per foreign creditor', creditor), ('Equal weight per unit of foreign debt', face)]:
    print(f'{label}: A={float(a):.1%}, B={float(b):.1%}, change={float(100 * (b - a)):+.1f} percentage points')
print(f'Foreign payouts: A={sum(r[3] for r in foreign)}, B={sum(r[4] for r in foreign)}; total estate payout=7200 in both regimes')
print('The same ledger supports opposite directional conclusions under two distinct recovery estimands.')
