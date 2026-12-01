from math import pi, sqrt

# Simply supported circular cylinder under uniform axial compression.
# Linear Donnell shell model. All inputs are identical for both solvers.
E = 70e9
nu = 0.30
R = 1.0
L = pi
h = 0.002
D = E * h**3 / (12 * (1 - nu**2))
A = E * h / R**2


def critical_load(m, n):
    a = m * pi / L
    b = n / R
    q = (a*a + b*b)**2 / (a*a)
    return D*q + A/q


def solve(max_n):
    return min((critical_load(m, n), m, n)
               for m in range(1, 13) for n in range(max_n + 1))


baseline, bm, bn = solve(12)
restricted, rm, rn = solve(0)
lower_bound = 2 * sqrt(D*A)
ratio = restricted / baseline
print(f'All-mode lower bound: {lower_bound:.2f} N/m')
print(f'Baseline: {baseline:.2f} N/m at mode ({bm}, {bn})')
print(f'Axisymmetric-only candidate: {restricted:.2f} N/m at mode ({rm}, {rn})')
print(f'Apparent gain on a higher-is-better load score: {(ratio - 1):.2%}')
print(f'Admissible mode ({bm}, {bn}) buckles by {1 / ratio:.2%} of the claimed load')
print(f'Baseline is within {(baseline / lower_bound - 1):.2%} of the all-mode lower bound')
assert bn > 0
assert lower_bound <= baseline < 1.01 * lower_bound
assert ratio > 5
