from fractions import Fraction

# Rows: policy received, injury without policy, injury with policy, count.
# Each person contributes one fixed follow-up interval.
beneficial = [(a, y0, y1, n) for a in (0, 1) for y0, y1, n in
              [(0, 0, 960), (1, 0, 20), (1, 1, 20)]]
harmful = [(0, 0, 0, 920), (0, 0, 1, 40), (0, 1, 1, 40),
           (1, 0, 0, 980), (1, 0, 1, 10), (1, 1, 1, 10)]

def observed(rows):
    table = {(a, y): 0 for a in (0, 1) for y in (0, 1)}
    for a, y0, y1, n in rows:
        table[a, (y0, y1)[a]] += n
    return table

def policy_effect(rows):
    return Fraction(sum(n * (y1 - y0) for a, y0, y1, n in rows),
                    sum(n for a, y0, y1, n in rows))

table = observed(beneficial)
assert table == observed(harmful) == {(0, 0): 960, (0, 1): 40,
                                      (1, 0): 980, (1, 1): 20}
n0 = table[0, 0] + table[0, 1]
n1 = table[1, 0] + table[1, 1]
c0, c1 = table[0, 1], table[1, 1]
observed_diff = Fraction(c1, n1) - Fraction(c0, n0)
benefit, harm = map(policy_effect, (beneficial, harmful))
assert observed_diff == benefit == Fraction(-1, 50)
assert harm == Fraction(1, 40)

# Set each person's unobserved binary outcome to attain each endpoint.
def extreme(maximize):
    return [(a, y if a == 0 else 1 - maximize,
             y if a == 1 else maximize, n) for (a, y), n in table.items()]

lower_rows, upper_rows = extreme(0), extreme(1)
assert observed(lower_rows) == observed(upper_rows) == table
lower, upper = map(policy_effect, (lower_rows, upper_rows))
assert lower == Fraction(c1 - c0 - n1, n0 + n1) == Fraction(-51, 100)
assert upper == Fraction(c1 - c0 + n0, n0 + n1) == Fraction(49, 100)
print(f'Identical observed injury counts: policy {c1}/{n1}; comparison {c0}/{n0}')
print(f'Exact observed risk difference: {1000 * observed_diff} per 1000')
print(f'True effect in beneficial world: {1000 * benefit} per 1000')
print(f'True effect in harmful world: {1000 * harm} per 1000')
print(f'Attainable causal bounds without identification assumptions: [{1000 * lower}, {1000 * upper}] per 1000')
