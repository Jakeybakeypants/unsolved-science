from fractions import Fraction


def readouts(shell):
    inner, outer = shell
    inner_total = sum(inner)
    outer_total = sum(outer)
    bulk_calcite = inner[0] + outer[0]
    bulk_aragonite = inner[1] + outer[1]
    return inner_total, outer_total, bulk_calcite, bulk_aragonite


def shell_at(step, inner_aragonite_parts):
    p = inner_aragonite_parts
    return ((step * (100 - p), step * p),
            (step * p, step * (100 - p)))


# Entries are mineral mass units, ordered (calcite, aragonite).
# Both polymorphs are CaCO3, so equal mineral mass also gives equal calcium mass.
max_residual = 0
for step in range(1, 61):
    reference = shell_at(step, 95)
    reversed_shell = shell_at(step, 5)
    observed = readouts(reference)
    predicted = readouts(reversed_shell)
    assert observed == (100 * step, 100 * step, 100 * step, 100 * step)
    max_residual = max(max_residual, *(abs(a - b) for a, b in zip(observed, predicted)))

inner_reference = Fraction(reference[0][1], sum(reference[0]))
inner_reversed = Fraction(reversed_shell[0][1], sum(reversed_shell[0]))
gap_pp = 100 * abs(inner_reference - inner_reversed)
assert max_residual == 0 and gap_pp == 90

# With equal layer masses and equal bulk phase masses, the free entry can
# range from zero to the entire layer mass without violating any marginal.
assert readouts(shell_at(60, 0)) == readouts(shell_at(60, 100)) == observed
print('60 time points: maximum discrepancy across both layer masses and both bulk phase masses =', max_residual)
print(f'Inner-layer aragonite: {float(inner_reference):.0%} versus {float(inner_reversed):.0%}; gap = {gap_pp} percentage points')
print('Sharp identified range of inner-layer aragonite given those exact readouts: 0% to 100%')
