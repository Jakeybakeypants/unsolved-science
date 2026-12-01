from math import isclose

DEBT_SERVICE = 12
RESERVE_CAP = 4
DISCOUNT_RATE = 0.08


def scenarios(pattern, uplift=0):
    return tuple(tuple(8 + 8 * int(bit == phase) + uplift for bit in pattern)
                 for phase in (0, 1))


def first_default(path):
    reserve = RESERVE_CAP
    for year, cash in enumerate(path, 1):
        balance = reserve + cash - DEBT_SERVICE
        if balance < 0:
            return year
        reserve = min(RESERVE_CAP, balance)
    return None


def metrics(paths):
    pv = sum(sum(cash / (1 + DISCOUNT_RATE) ** year
                 for year, cash in enumerate(path, 1))
             for path in paths) / len(paths)
    marginal_shortfalls = tuple(sum(cash < DEBT_SERVICE for cash in year) / len(paths)
                                for year in zip(*paths))
    failures = tuple(first_default(path) for path in paths)
    default_rate = sum(year is not None for year in failures) / len(paths)
    return pv, marginal_shortfalls, default_rate, failures


baseline = scenarios((0, 1, 0, 1, 0, 1, 0, 1))
clustered = scenarios((0, 0, 1, 1, 0, 0, 1, 1))
boosted = scenarios((0, 0, 1, 1, 0, 0, 1, 1), uplift=1)
assert tuple(map(sorted, zip(*baseline))) == tuple(map(sorted, zip(*clustered)))
a, b, c = map(metrics, (baseline, clustered, boosted))
assert isclose(a[0], b[0]) and c[0] > a[0]
assert a[1] == b[1] == c[1] == (0.5,) * 8
assert (a[2], b[2], c[2]) == (0, 1, 1)
for label, result in zip(('alternating baseline', 'clustered', 'clustered plus uplift'), (a, b, c)):
    pv, shortfalls, default_rate, failures = result
    print(f'{label}: expected cash-flow PV={pv:.6f}, annual shortfall probability={shortfalls[0]:.0%} in every year, lifetime default={default_rate:.0%}, first default years={failures}')
print(f'Ranking reversal: expected PV improves by {c[0] - a[0]:.6f} while lifetime default rises from {a[2]:.0%} to {c[2]:.0%}.')
