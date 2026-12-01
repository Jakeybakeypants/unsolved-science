from fractions import Fraction as Q

q = Q(7, 4)
convergent = (7, 2, 2, 1, 2, 2)
periodic = (14, 1, 6, 1, 7, 1)


def step(coefficients, current, previous):
    a, b, c, d, e, f = map(Q, coefficients)
    return (a + b * current + c * previous) / (d + e * current + f * previous)


def orbit(coefficients, previous, current, count):
    values = [Q(previous), Q(current)]
    for _ in range(count):
        values.append(step(coefficients, values[-1], values[-2]))
    return values


first = orbit(convergent, q, q, 128)
second = orbit(periodic, q, q, 128)
assert first == second
residual = max(abs(value - q) for value in first)
assert residual == 0
print(f'Both recurrences: 128 exact updates at the equilibrium; maximum error = {residual}')

# Check a universal convergence certificate for the first recurrence.
a, b, c, d, e, f = map(Q, convergent)
assert d > 0 and e > 0 and f > 0
assert a > d and b == e and c == f
# Thus every update on positive inputs is greater than one.
# Subtracting q gives this numerator in centered coordinates.
assert a - q * d + (b - q * e) * q + (c - q * f) * q == 0
assert b - q * e == c - q * f == -Q(3, 2)
# Once both inputs exceed one, the denominator exceeds d + e + f.
factor = (abs(b - q * e) + abs(c - q * f)) / (d + e + f)
assert factor == Q(3, 5) < 1
print(f'First recurrence: after two updates, the maximum error in the state pair contracts by at least a factor of {factor} every two updates')

# Two exact equalities certify the second orbit for all time.
assert step(periodic, Q(1), Q(3)) == 3
assert step(periodic, Q(3), Q(1)) == 1
print('Second recurrence: positive initial values 3, 1 yield the exact cycle 3, 1, 3, 1 forever; limsup minus liminf = 2')
print('Result: identical exact equilibrium evidence, opposite truth values for global convergence to 7/4')
