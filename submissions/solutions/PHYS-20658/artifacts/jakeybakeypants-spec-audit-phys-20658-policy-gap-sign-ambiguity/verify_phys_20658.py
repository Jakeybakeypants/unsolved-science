from fractions import Fraction as F


def make_world(harmful):
    rows = []
    for group in (0, 1):
        for latent in range(8):
            policy = latent // 4
            if group == 0:
                y0 = y1 = latent % 2
            else:
                observed = int(latent % 4 < (3 if policy else 1))
                y0 = int(not harmful) if policy else observed
                y1 = observed if policy else int(harmful)
            rows.append((group, policy, y0, y1))
    return rows


def observe(rows):
    return [(g, a, y1 if a else y0) for g, a, y0, y1 in rows]


def brier(rows, predict):
    return sum((predict(g, a) - y) ** 2 for g, a, y in rows) / len(rows)


def risk(rows, group, policy):
    outcomes = [row[2 + policy] for row in rows if row[0] == group]
    return F(sum(outcomes), len(outcomes))


def gap_change(rows):
    return (risk(rows, 1, 1) - risk(rows, 0, 1)) - (risk(rows, 1, 0) - risk(rows, 0, 0))


def predict(g, a):
    return F(1 + 2 * a, 4) if g else F(1, 2)


harmful = make_world(True)
beneficial = make_world(False)
observed = observe(harmful)
assert observed == observe(beneficial)
print('Observed exclusion rates and cell sizes in both worlds:')
for g in (0, 1):
    for a in (0, 1):
        cell = [y for group, policy, y in observed if (group, policy) == (g, a)]
        assert len(cell) == 4 and 0 < sum(cell) < len(cell)
        print(f'  group={g} policy={a}: risk={F(sum(cell), len(cell))}, n={len(cell)}')

baseline = brier(observed, lambda g, a: F(1, 2))
model = brier(observed, predict)
assert (baseline, model, baseline - model) == (F(1, 4), F(7, 32), F(1, 32))
print(f'Illustrative observational Brier score: {model} versus baseline {baseline}; improvement {baseline - model} in both worlds')

widening = gap_change(harmful)
narrowing = gap_change(beneficial)
assert (widening, narrowing) == (F(3, 4), -F(1, 4))
print(f'Identical observable data and scores, but interventional gap changes are {widening:+.0%} and {narrowing:+.0%} of the probability scale')
