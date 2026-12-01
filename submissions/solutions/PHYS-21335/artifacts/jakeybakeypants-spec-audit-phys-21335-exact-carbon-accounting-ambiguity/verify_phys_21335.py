from fractions import Fraction


def account(baseline, captured, stored, added_emissions):
    assert 0 <= stored <= captured <= baseline
    assert added_emissions >= 0
    residual = baseline - captured
    chain_release = captured - stored
    project_emissions = residual + chain_release + added_emissions
    return Fraction(stored, baseline), baseline - project_emissions


baseline, captured, stored = 100, 90, 85
case_a = account(baseline, captured, stored, 10)
case_b = account(baseline, captured, stored, 100)
assert case_a == (Fraction(17, 20), 75)
assert case_b == (Fraction(17, 20), -15)
print(f'Both cases: baseline {baseline}, captured {captured}, stored {stored} tonnes CO2')
print(f'Case A: exact storage ratio {case_a[0]}, net avoided {case_a[1]} tonnes CO2')
print(f'Case B: exact storage ratio {case_b[0]}, net avoided {case_b[1]} tonnes CO2')
print(f'Net avoidance differs by {case_a[1] - case_b[1]} tonnes CO2 and changes sign')
