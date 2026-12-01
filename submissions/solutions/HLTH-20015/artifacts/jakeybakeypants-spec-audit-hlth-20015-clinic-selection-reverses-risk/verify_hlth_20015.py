from fractions import Fraction


def odds_ratio(table):
    (control_cases, control_non_cases), (bipolar_cases, bipolar_non_cases) = table
    return Fraction(bipolar_cases * control_non_cases, bipolar_non_cases * control_cases)


def risk_ratio(table):
    control, bipolar = table
    return Fraction(bipolar[0], sum(bipolar)) / Fraction(control[0], sum(control))


observed = ((800, 7200), (1600, 6400))
worlds = (
    ('Positive association', ((1000, 9000), (2000, 8000)), Fraction(2)),
    ('Null association', ((1800, 8200), (1800, 8200)), Fraction(1)),
    ('Inverse association', ((2400, 7600), (1800, 8200)), Fraction(3, 4)),
)

assert odds_ratio(observed) == Fraction(9, 4)
assert risk_ratio(observed) == 2
print('Rows: without and with bipolar disorder. Columns: with and without chronic migraine.')
print(f'Shared observed table: {observed}; OR = {float(odds_ratio(observed)):.2f}; RR = {float(risk_ratio(observed)):.2f}')
for label, population, expected_rr in worlds:
    selection = tuple(
        tuple(Fraction(selected, total) for selected, total in zip(selected_row, population_row))
        for selected_row, population_row in zip(observed, population)
    )
    reconstructed = tuple(
        tuple(total * rate for total, rate in zip(population_row, selection_row))
        for population_row, selection_row in zip(population, selection)
    )
    enrollment_by_group = tuple(Fraction(sum(selected), sum(total)) for selected, total in zip(observed, population))
    assert all(0 < rate < 1 for row in selection for rate in row)
    assert enrollment_by_group == (Fraction(4, 5), Fraction(4, 5))
    assert reconstructed == observed
    assert risk_ratio(population) == expected_rr
    print(f'{label}: population RR = {float(risk_ratio(population)):.2f}; population OR = {float(odds_ratio(population)):.4f}')
    print('  Selection rates by cell:', tuple(tuple(str(rate) for rate in row) for row in selection))

print('The full observed table and 80 percent enrollment in each group are compatible with opposite population associations.')
