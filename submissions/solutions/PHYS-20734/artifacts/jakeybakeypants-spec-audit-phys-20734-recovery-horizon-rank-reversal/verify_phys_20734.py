from fractions import Fraction as F

STOCK = (F(50), F(50))
OOIP = sum(STOCK)
RATE_CAP = F(40)


def recovery(fractions, years=10):
    remaining = STOCK
    cumulative = F(0)
    scores = {}
    for year in range(1, years + 1):
        produced = tuple(stock * share for stock, share in zip(remaining, fractions))
        assert all(0 <= amount <= stock for amount, stock in zip(produced, remaining))
        assert sum(produced) <= RATE_CAP
        remaining = tuple(stock - amount for stock, amount in zip(remaining, produced))
        cumulative += sum(produced)
        assert cumulative + sum(remaining) == OOIP
        scores[year] = 100 * cumulative / OOIP
    return scores


baseline = recovery((F(1, 4), F(1, 4)))
candidate = recovery((F(3, 4), F(1, 64)))
lead_early = candidate[1] - baseline[1]
lead_late = candidate[10] - baseline[10]
assert lead_early == F(425, 32)
assert lead_late < -35
print('Same deterministic reservoir inventory, annual production cap, and baseline')
print('Exact oil material balance verified for both strategies in every year')
for year in (1, 10):
    delta = candidate[year] - baseline[year]
    verdict = 'beats baseline' if delta > 0 else 'loses to baseline'
    print(f'Year {year:2}: baseline={float(baseline[year]):.4f}% OOIP, candidate={float(candidate[year]):.4f}% OOIP, delta={float(delta):+.4f} percentage points: {verdict}')
print('Changing only the scoring horizon reverses the verdict.')
