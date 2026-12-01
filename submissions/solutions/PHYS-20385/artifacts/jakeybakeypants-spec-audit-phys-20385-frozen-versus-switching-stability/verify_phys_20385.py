from fractions import Fraction as Q


def matmul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2)) for i in range(2))


def matvec(a, x):
    return tuple(sum(a[i][j] * x[j] for j in range(2)) for i in range(2))


def det(a):
    return a[0][0] * a[1][1] - a[0][1] * a[1][0]


d = Q(1, 2)
b = Q(5, 3)


def closed_loop(theta):
    return ((d, b * theta), (-b * (1 - theta), d))


# For constant theta, trace = 2*d and determinant = d*d + b*b*theta*(1-theta).
# The discriminant is -4*b*b*theta*(1-theta), so both roots have
# squared modulus equal to the determinant, including the repeated endpoints.
# The bound is universal because theta*(1-theta) = 1/4 - (theta-1/2)^2.
rho_sq_max = d*d + b*b/4
assert det(closed_loop(Q(1, 2))) == rho_sq_max == Q(17, 18) < 1
assert det(closed_loop(Q(0))) == det(closed_loop(Q(1))) == d*d
print(f'Every constant theta in [0,1] is Schur stable; exact max spectral radius squared: {rho_sq_max}')

# The sequence 0, 1, 0, 1 uses the very same uncertainty interval.
period = matmul(closed_loop(Q(1)), closed_loop(Q(0)))
x0 = (Q(3), Q(1))
lam = Q(-9, 4)
assert matvec(period, x0) == tuple(lam * v for v in x0)
assert abs(lam) > 1
x = x0
for _ in range(10):
    x = matvec(period, x)
ratio = max(map(abs, x)) / max(map(abs, x0))
assert ratio == abs(lam)**10 > 3000
print(f'Alternating admissible endpoints: exact two-step eigenvalue {lam}')
print(f'After 20 steps: exact infinity-norm amplification {ratio}, greater than 3000')
print('The stability verdict changes with the uncertainty quantifier, not with numerical precision.')
