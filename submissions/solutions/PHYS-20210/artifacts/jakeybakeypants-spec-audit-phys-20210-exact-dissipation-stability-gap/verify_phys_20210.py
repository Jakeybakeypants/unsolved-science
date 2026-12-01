from fractions import Fraction as F


def at(coeffs, x):
    return sum(a * x**k for k, a in enumerate(coeffs))


m = 4
n = 4 * m + 2
forces = {}
for sign in (1, -1):
    # Unit-mass plant: q' = v, v' = -v - force(q).
    force = [F(0)] * n
    force[1], force[2 * m + 1], force[4 * m + 1] = F(1), F(2 * sign), F(1)
    forces[sign] = force

    # Construct the potential independently by completing the square.
    # V(q) = q^2 * (c + (q^(2*m) + shift)^2 / n).
    shift = F(sign * n, 2 * (m + 1))
    c = F(1, 2) - shift**2 / n
    assert c == F(8, 25)
    potential = [F(0)] * (n + 1)
    potential[2] = c + shift**2 / n
    potential[2 * m + 2] = 2 * shift / n
    potential[n] = F(1, n)
    derivative = [k * potential[k] for k in range(1, n + 1)]

    # In d/dt(V(q) + v^2/2), cancel every q^k*v term exactly.
    mixed = [a - b for a, b in zip(derivative, force)]
    assert all(a == 0 for a in mixed)
    velocity_squared_coeff = -1
    print(f'sign {sign:+d}: E >= {c}*q^2 + v^2/2, dE/dt = {velocity_squared_coeff}*v^2')

first_difference = next(k for k, (a, b) in enumerate(zip(forces[1], forces[-1])) if a != b)
assert first_difference == 9
print(f'Closed-loop Taylor coefficients agree through degree {first_difference - 1}')

q, v = F(1), F(0)
rhs_plus = (v, -v - at(forces[1], q))
rhs_minus = (v, -v - at(forces[-1], q))
assert rhs_plus == (0, -4) and rhs_minus == (0, 0)
print(f'At (q,v)=(1,0): plus vector field = {rhs_plus}, minus vector field = {rhs_minus}')
print('Plus: q*(1+q^8)^2 vanishes only at zero, so LaSalle gives global convergence.')
print('Minus: the trajectory from (1,0) stays exactly distance 1 from the target forever.')
