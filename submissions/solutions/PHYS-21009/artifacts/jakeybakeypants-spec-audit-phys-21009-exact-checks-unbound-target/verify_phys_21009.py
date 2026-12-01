from fractions import Fraction as F

# Flat Friedmann backgrounds with separately conserved fluids.
# n = 3(1 + w), and E2(z) = H(z)^2 / H(0)^2.
# These are counterexamples to target identifiability, not SST models.
powers = (0, 2, 3, 4)
a = tuple(F(v, 100) for v in (60, 0, 40, 0))
b = tuple(F(v, 100) for v in (56, 17, 22, 5))


def e2(weights, z):
    return sum(c * (1 + z) ** n for n, c in zip(powers, weights))


def q0(weights):
    return sum(c * n for n, c in zip(powers, weights)) / 2 - 1


def conserved(weights):
    # Coefficient check for a*d(rho)/da + 3*(rho + p) = 0.
    for n, c in zip(powers, weights):
        w = F(n, 3) - 1
        if not (-1 <= w <= 1 and c >= 0 and -n * c + 3 * (1 + w) * c == 0):
            return False
    return True


for label, weights in (('A', a), ('B', b)):
    assert conserved(weights)
    assert e2(weights, 0) == 1
    assert q0(weights) == F(-2, 5)
    assert e2(weights, 1) == F(19, 5)
    print(f'{label}: exact conservation, E2(0)={e2(weights, 0)}, q0={q0(weights)}, E2(1)={e2(weights, 1)}')

high_a, high_b = e2(a, 9), e2(b, 9)
gap = high_b - high_a
assert high_a == F(2003, 5)
assert high_b == F(18439, 25)
assert gap == F(8424, 25)
print(f'At z=9: E2_A={high_a}, E2_B={high_b}, exact gap={gap}')
print(f'Relative discrepancy in E2 versus A: {100 * gap / high_a} percent')
print('No catalog verifier was run; the checks above are explicit illustrative certificates.')
