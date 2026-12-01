from fractions import Fraction as F

# ---- Toy 'exact_numeric_verifier' of the kind the PHYS-20702 criteria describe ----
# Criteria: 'Formal proof or exact algebraic/numeric verification with zero approximation'.
# The catalog gives no checkable claim, so any exactly-true arithmetic fact passes.

ATOMIC_MASS = {'C': F(12), 'H': F(1), 'O': F(16), 'Ca': F(40), 'Si': F(28)}

def atoms(side):
    tot = {}
    for coeff, formula in side:
        for el, n in formula.items():
            tot[el] = tot.get(el, 0) + coeff * n
    return tot

def exact_verify(payload):
    # Exact rational arithmetic, zero approximation. Note: the 'conclusion'
    # field cannot be checked because the spec defines no objective or metric.
    rx = payload['reaction']
    ok_balance = atoms(rx['lhs']) == atoms(rx['rhs'])
    co2 = sum(ATOMIC_MASS[e] * n for e, n in {'C': 1, 'O': 2}.items())
    ok_mass = F(payload['co2_molar_mass']) == co2
    return ok_balance and ok_mass

CO2 = {'C': 1, 'O': 2}
photo = {
    'lhs': [(6, CO2), (6, {'H': 2, 'O': 1})],
    'rhs': [(1, {'C': 6, 'H': 12, 'O': 6}), (6, {'O': 2})],
}
mineral = {
    'lhs': [(1, CO2), (1, {'Ca': 1, 'Si': 1, 'O': 3})],
    'rhs': [(1, {'Ca': 1, 'C': 1, 'O': 3}), (1, {'Si': 1, 'O': 2})],
}

A = {'reaction': mineral, 'co2_molar_mass': '44',
     'conclusion': 'geologic sequestration is the better CO2 strategy'}
B = {'reaction': photo, 'co2_molar_mass': '44',
     'conclusion': 'biological recycling is the better CO2 strategy'}
print('Payload A (pro-sequestration) accepted:', exact_verify(A))
print('Payload B (pro-recycling)     accepted:', exact_verify(B))
print('Contradictory conclusions BOTH pass the exact verifier ->',
      exact_verify(A) and exact_verify(B))

# ---- Unidentifiable objective: winner of the title's comparison depends on unspecified params ----
# cost per tonne CO2 *retained* after n centuries (exact rationals)
seq_cost, seq_keep = F(50), F(999, 1000)  # leakage 0.1 %/century
bio_cost, bio_keep = F(20), F(9, 10)      # 10 %/century returns to atmosphere

def eff(cost, keep, n):
    return cost / keep ** n

flip = None
for n in range(1, 60):
    s, b = eff(seq_cost, seq_keep, n), eff(bio_cost, bio_keep, n)
    if n in (1, 5, 8, 9, 10, 30):
        print('n=%2d centuries: seq=%8.2f bio=%8.2f winner=%s'
              % (n, float(s), float(b), 'bio' if b < s else 'seq'))
    if flip is None and b > s:
        flip = n
print('Winner flips at horizon n =', flip, 'centuries; spec fixes no horizon, cost, or leakage')
assert exact_verify(A) and exact_verify(B) and flip == 9
print('PROOF COMPLETE: exact tier cannot discriminate the two sides; ranking is parameter-dependent.')
