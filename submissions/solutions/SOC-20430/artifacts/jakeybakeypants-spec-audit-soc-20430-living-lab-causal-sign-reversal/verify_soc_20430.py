from fractions import Fraction

# Synthetic endpoint: meets a prespecified food-security threshold at 12 months.
# Each row is (outcome without program, outcome with program,
# count without program, count with program).
beneficial = [(0, 0, 200, 200), (0, 1, 100, 100), (1, 1, 200, 200)]
harmful = [(0, 0, 300, 100), (1, 0, 100, 100), (1, 1, 100, 300)]


def audit(rows):
    observed = [[0, 0], [0, 0]]
    effect_sum = 0
    total = 0
    uptake = []
    for y0, y1, n0, n1 in rows:
        assert n0 > 0 and n1 > 0
        observed[0][y0] += n0
        observed[1][y1] += n1
        effect_sum += (y1 - y0) * (n0 + n1)
        total += n0 + n1
        uptake.append(Fraction(n1, n0 + n1))
    gap = Fraction(observed[1][1], sum(observed[1])) - Fraction(observed[0][1], sum(observed[0]))
    return observed, gap, Fraction(effect_sum, total), uptake


a = audit(beneficial)
b = audit(harmful)
assert a[0] == b[0] == [[300, 200], [200, 300]]
assert a[1] == b[1] == Fraction(1, 5)
assert a[2] == Fraction(1, 5) and b[2] == Fraction(-1, 5)
print('Identical observed counts: rows are nonparticipants and participants; columns are failure and success.')
print(a[0])
print(f'Observed participant-minus-nonparticipant gap in both worlds: {float(a[1]):+.1%}')
for label, result in [('Beneficial', a), ('Harmful', b)]:
    uptake = ', '.join(f'{float(p):.0%}' for p in result[3])
    print(f'{label} world: true average causal effect {float(result[2]):+.1%}; uptake by latent response type: {uptake}')
print(f'Identical observed data hide a {100 * float(a[2] - b[2]):.0f}-percentage-point causal difference.')
