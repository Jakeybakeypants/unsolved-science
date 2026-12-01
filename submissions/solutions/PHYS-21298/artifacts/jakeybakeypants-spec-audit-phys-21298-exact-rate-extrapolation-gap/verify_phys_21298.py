from fractions import Fraction

# x = E / E_ref and beta = E_ref / (k_B T).
# For a cross section proportional to exp(-a*x), the reduced
# Maxwellian rate is the integral of x*exp(-(a+beta)*x), exactly.
def kernel(a, beta):
    return Fraction(1, (a + beta) ** 2)


scales = (1, 4, 64)
u = [kernel(a, 1) for a in scales]
v = [kernel(a, 2) for a in scales]
w = [u[(i + 1) % 3] * v[(i + 2) % 3] - u[(i + 2) % 3] * v[(i + 1) % 3] for i in range(3)]
positive = [max(c, Fraction(0)) for c in w]
negative = [max(-c, Fraction(0)) for c in w]
assert all(c >= 0 for c in positive + negative)


def rate(coefficients, beta):
    return sum(c * kernel(a, beta) for a, c in zip(scales, coefficients))


normalization = rate(positive, 1)
assert normalization > 0
model_a = [c / normalization for c in positive]
model_b = [c / normalization for c in negative]
for label, model in [('A', model_a), ('B', model_b)]:
    print(f'Model {label} exponential coefficients at scales {scales}: {[str(c) for c in model]}')
for beta in (1, 2):
    a, b = rate(model_a, beta), rate(model_b, beta)
    assert a == b and a > 0
    print(f'beta={beta}: A={a}, B={b}, exact residual={a - b}')

a, b = rate(model_a, 64), rate(model_b, 64)
assert b > 0
ratio = a / b
assert ratio > 20
print(f'beta=64: A={a}, B={b}, exact rate ratio={ratio}')
print(f'Rate ratio for display: {float(ratio):.3f}x')