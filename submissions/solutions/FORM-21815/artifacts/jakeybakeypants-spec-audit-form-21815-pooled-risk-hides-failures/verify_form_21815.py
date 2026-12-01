from collections import Counter
from fractions import Fraction as F

# Fixed evaluation set: each language pair has 80 adequate and 20 inadequate translations.
fixture = [(pair, bad) for pair in ('A', 'B') for bad in [0] * 80 + [1] * 20]
cutoff = F(9, 10)
low = F(7, 10)

def predictions(high_bad):
    quota = {(pair, bad): high_bad[pair] if bad else 50 - high_bad[pair]
             for pair in high_bad for bad in (0, 1)}
    rows = []
    for pair, bad in fixture:
        key = (pair, bad)
        score = cutoff if quota[key] > 0 else low
        if score == cutoff:
            quota[key] -= 1
        rows.append((pair, bad, score))
    assert not any(quota.values())
    return rows

def pooled_table(rows):
    return Counter((score, bad) for _, bad, score in rows)

def coverage_risk(rows, pair=None):
    cohort = [(bad, score) for group, bad, score in rows if pair is None or group == pair]
    kept = [bad for bad, score in cohort if score >= cutoff]
    return F(len(kept), len(cohort)), F(sum(kept), len(kept))

balanced = predictions({'A': 5, 'B': 5})
skewed = predictions({'A': 0, 'B': 10})
table = pooled_table(balanced)
assert table == pooled_table(skewed)
for score in (low, cutoff):
    good, bad = table[score, 0], table[score, 1]
    assert F(good, good + bad) == score
    print(f'Both estimators at score {score}: {good} adequate, {bad} inadequate; exactly calibrated in aggregate')
assert coverage_risk(balanced) == coverage_risk(skewed) == (F(1, 2), F(1, 10))
assert [coverage_risk(balanced, p) for p in ('A', 'B')] == [(F(1, 2), F(1, 10))] * 2
assert [coverage_risk(skewed, p) for p in ('A', 'B')] == [(F(1, 2), F(0)), (F(1, 2), F(1, 5))]
cap = F(3, 20)
for name, rows in [('balanced', balanced), ('skewed', skewed)]:
    coverage, pooled = coverage_risk(rows)
    risks = {p: coverage_risk(rows, p)[1] for p in ('A', 'B')}
    pooled_pass = pooled <= cap
    pair_pass = max(risks.values()) <= cap
    assert pooled_pass and pair_pass == (name == 'balanced')
    print(f'{name}: coverage={coverage}, pooled error={pooled}, A error={risks["A"]}, B error={risks["B"]}, pooled cap pass={pooled_pass}, per-pair cap pass={pair_pass}')
print('Identical pooled score-label tables imply identical pooled threshold curves, despite opposite outcomes under the per-pair cap.')
