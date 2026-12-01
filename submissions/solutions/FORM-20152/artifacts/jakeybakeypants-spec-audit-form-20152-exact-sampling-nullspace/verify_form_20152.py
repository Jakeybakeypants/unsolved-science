from fractions import Fraction


def basis_value(k, sine, t):
    quarter_turns = 4 * k * t
    assert quarter_turns.denominator == 1
    table = (0, 1, 0, -1) if sine else (1, 0, -1, 0)
    return table[quarter_turns.numerator % 4]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


basis = ((0, False), (1, False), (1, True), (2, False), (2, True))
grid = [Fraction(j, 4) for j in range(4)]
rows = [tuple(basis_value(k, sine, t) for k, sine in basis) for t in grid]
cols = list(zip(*rows))
gram = [[dot(a, b) for b in cols] for a in cols]
diag = (4, 2, 2, 4, 0)
assert gram == [[diag[i] if i == j else 0 for j in range(5)] for i in range(5)]

candidate = (1, 0, 0, 0, 0)
alternative = (1, 0, 0, 0, 10)
data = [dot(row, alternative) for row in rows]
recovered = tuple(Fraction(dot(col, data), norm) for col, norm in zip(cols[:4], diag[:4], strict=True))
assert recovered == candidate[:4]
residuals = [sum((dot(row, c) - y) ** 2 for row, y in zip(rows, data, strict=True)) for c in (candidate, alternative)]
assert residuals == [0, 0]

witness = Fraction(1, 8)
values = [sum(a * basis_value(k, sine, witness) for a, (k, sine) in zip(c, basis, strict=True) if a) for c in (candidate, alternative)]
# Continuous Fourier orthogonality on the unit interval gives this energy.
difference = [b - a for a, b in zip(candidate, alternative, strict=True)]
error_energy = difference[0] ** 2 + Fraction(sum(a * a for a in difference[1:]), 2)
assert values == [1, 11] and error_energy == 50
print('Exact sample vector:', data)
print('Sample Gram diagonal:', diag, '| rank without and with Nyquist sine: 4, 4')
print('Exact squared sample residuals:', residuals)
print('Signal values at t = 1/8:', values)
print('Continuous squared L2 reconstruction error:', error_energy)
