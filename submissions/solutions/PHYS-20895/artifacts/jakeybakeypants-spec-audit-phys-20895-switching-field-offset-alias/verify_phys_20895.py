from math import exp

# Synthetic test of identifiability, not a fit to the cited paper.
# x is applied field divided by a positive reference field.
# The response is the natural log of a fixed switching-time statistic.
x0, x1, x2 = 0.95, 1.0, 1.05

def inverse_square(x):
    return 12.0 * (1.0 / x**2 - 1.0)

s01 = (inverse_square(x0) - inverse_square(x1)) / (x1 - x0)
s12 = (inverse_square(x1) - inverse_square(x2)) / (x2 - x1)
r = s01 / s12
bias = (r * x0 - x2) / (r - 1.0)
strength = s01 * (x0 - bias) * (x1 - bias)
baseline = inverse_square(x1) - strength / (x1 - bias)

def biased_inverse_field(x):
    return baseline + strength / (x - bias)

check = 0.60
assert 0.0 < bias < min(x0, x1, x2, check)
assert strength > 0.0
print(f'Fitted opposing field as a fraction of reference field: {bias:.6f}')
print('Applied field | inverse-square log time | biased inverse-field log time')
for x in (x0, x1, x2, check):
    print(f'{x:13.2f} | {inverse_square(x):23.12f} | {biased_inverse_field(x):27.12f}')
residual = max(abs(inverse_square(x) - biased_inverse_field(x)) for x in (x0, x1, x2))
gap = abs(inverse_square(check) - biased_inverse_field(check))
ratio = exp(gap)
print(f'Maximum log-time residual at the three confirmation fields: {residual:.3g}')
print(f'At the withheld field {check:.2f}, the slower predicted switching time is {ratio:.2f} times the faster one.')
assert residual < 1e-12
assert ratio > 10.0
