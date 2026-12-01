from fractions import Fraction as Q


def squared_integral(coeffs, length=1):
    return sum(Q(a * b, i + j + 1) * length ** (i + j + 1)
               for i, a in enumerate(coeffs) for j, b in enumerate(coeffs))


def potential(x, cutoff, tail):
    return 0 if x < cutoff else tail


# Half-line Dirichlet operators H_c = -d^2/dx^2 + V_c, c in {0, 1}.
# V_c is zero before R and c after R. A value at a single point is immaterial.
# On every common zero-potential box of length B, the eigenvalues are
# pi squared times (n/B)^2. Represent the coefficients exactly.
boxes = (8, 32, 128)
R = 1 + max(boxes)
for B in boxes:
    assert all(potential(x, R, 0) == potential(x, R, 1) == 0
               for x in (0, Q(B, 2), B))
    coeffs = tuple(Q(n, B) ** 2 for n in range(1, 5))
    print(f'Box [0, {B}]: first four eigenvalue coefficients of pi^2, both operators: {coeffs}')

# At energy zero, the same shooting data give y=R+1-x before R.
# The shared trace at R is (1, -1). In tail coordinate t=x-R,
# y_0=1-t and y_1=exp(-t) have precisely this trace and solve H_c y=0.
# These are ODE solutions; they are not asserted to be Dirichlet eigenfunctions.
trace = (R + 1 - R, -1)
assert trace == (1, -1)
prefix = squared_integral((R + 1, -1), R)
assert prefix == Q((R + 1) ** 3 - 1, 3)
step_total = prefix + Q(1, 2)
print(f'Shared shooting trace at R={R}: {trace}; shared prefix norm squared: {prefix}')
print(f'Step solution norm squared on the entire half-line: {step_total}')
for T in (10, 100, 1000):
    free_total = prefix + squared_integral((1, -1), T)
    assert free_total - prefix == Q((T - 1) ** 3 + 1, 3)
    print(f'Free solution norm squared on [0, {R + T}]: {free_total}')

# b(t)=t^2(1-t)^2, extended by zero, has b=b_prime=0 at the endpoints.
# Stretch it to a distant tail interval of length L and normalize it.
# At E=c the squared residual is integral(b_second^2)/integral(b^2)/L^4.
b = (0, 0, 1, -2, 1)
ddb = tuple(i * (i - 1) * b[i] for i in range(2, len(b)))
ratio = squared_integral(ddb) / squared_integral(b)
assert ratio == 504
for L in (16, 64, 256):
    print(f'Packet on [{R + L}, {R + 2 * L}]: squared residual at E=c is {ratio / L ** 4} for either c')

# Imposing an extra Dirichlet condition at R changes the resolvent by
# finite rank and preserves essential spectrum. The split finite interval
# has compact resolvent and the constant half-line tail has spectrum
# [c, infinity) by the sine transform. The packets also witness the edges.
print('Exact essential spectra: free [0, infinity), step [1, infinity).')
print('Thus E=0 is essential for the free operator and distance 1 from the step essential spectrum.')
print('The same exact finite data determine neither essential membership nor square integrability of the specified shooting solution.')
