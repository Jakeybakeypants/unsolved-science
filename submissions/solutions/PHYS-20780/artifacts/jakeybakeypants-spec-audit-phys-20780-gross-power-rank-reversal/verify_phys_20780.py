from fractions import Fraction as F


def audit(label, permeability, auxiliary):
    # Normalized pressure-retarded osmosis model: 0 <= p <= delta_pi.
    delta_pi = F(2)
    p = delta_pi / 2
    flux = permeability * (delta_pi - p)
    gross = p * flux
    net = gross - auxiliary

    # Exact coefficient identity, in ascending powers of p:
    # gross_max - gross(p) = permeability * (p - delta_pi / 2)**2.
    lhs = (gross, -permeability * delta_pi, permeability)
    rhs = (permeability * (delta_pi / 2)**2,
           -2 * permeability * (delta_pi / 2), permeability)
    assert lhs == rhs
    assert permeability > 0 and 0 <= p <= delta_pi and auxiliary >= 0
    # With a constant auxiliary load, the same p globally maximizes net power.
    osmotic_input = delta_pi * flux
    membrane_dissipation = (delta_pi - p) * flux
    assert osmotic_input == gross + membrane_dissipation
    assert osmotic_input == net + membrane_dissipation + auxiliary
    print(f'{label}: p={p}, flux={flux}, max gross={gross}, auxiliary={auxiliary}, max net={net}')
    return gross, net


a = audit('A', F(1), F(5, 4))
b = audit('B', F(3, 4), F(1, 4))
c = audit('C', F(1), F(1, 4))
assert a[0] > b[0] and a[1] < 0 < b[1]
assert a[0] == c[0] and a[1] < 0 < c[1]
print(f'A versus B: gross advantage={a[0] - b[0]}, net advantage={a[1] - b[1]}')
print(f'A versus C: identical gross={a[0]}, net difference={c[1] - a[1]}')
print('Exact gross-power verification neither determines the net-power ranking nor identifies the sign of net output.')
