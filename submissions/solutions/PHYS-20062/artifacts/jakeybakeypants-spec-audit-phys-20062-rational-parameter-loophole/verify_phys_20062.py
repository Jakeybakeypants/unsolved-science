from fractions import Fraction as F


def value(coeffs, x):
    result = 0
    for coeff in reversed(coeffs):
        result = result * x + coeff
    return result


def derivative(coeffs):
    return [k * coeffs[k] for k in range(1, len(coeffs))]


# Curve velocity is (a*(1-t*t), 2*a*t, c*(1+t*t)).
# Its speed is 1+t*t. The rational unit tangent is
# T=(a*C,a*S,c), where C=(1-t*t)/(1+t*t), S=2*t/(1+t*t).
# The reference normals are n=(-S,C,0), b=(-c*C,-c*S,a).
# Their spin is n' dot b = 2*c/(1+t*t).
a, c = F(4, 5), F(3, 5)
assert a*a + c*c == 1

# Over the complex numbers any rational adapted frame gives a
# nonzero rational rotation z, after fixing its orientation.
# RM forces z'/z = -2*i*c/(1+t*t). At t=i its residue is
# (-2*i*c)/(2*i) = -c, but rational log derivatives have
# integer residues, equal to orders of zeros or poles.
residue = -c
assert residue.denominator != 1
print(f'Original parameter: required residue at t=i is {residue}; no rational RM frame exists.')

# Pull back by t=N(q)/D(q), the tangent of five times arctan(q).
# D is positive on |q| <= 1/10, since D >= 1-10/100 there.
# The derivative identity below makes this map regular there.
N = [0, 5, 0, -10, 0, 1]
D = [1, 0, -10, 0, 5]
dN, dD = derivative(N), derivative(D)
assert 1 - 10 * F(1, 10)**2 > 0

# Both sides are polynomials of degree at most ten, so agreement
# at eleven distinct integers certifies the exact identity.
for q in range(-5, 6):
    n, d = value(N, q), value(D, q)
    wronskian = value(dN, q)*d - n*value(dD, q)
    assert (1+q*q)*wronskian == 5*(d*d+n*n)
print('Exact identity: (1+q^2)*(N\'D-ND\') = 5*(D^2+N^2).')

# The pulled-back basis therefore has spin 10*c/(1+q*q).
# Rotate it by z(q)=((1+i*q)/(1-i*q))**(-3), a unit-modulus
# rational function with rational real and imaginary parts.
# Its phase derivative has numerator -6 over 1+q*q.
power = -3
assert 10*c + 2*power == 0
print(f'New parameter: exact spin numerator {10*c} + ({2*power}) = {10*c+2*power}.')
print('The same regular arc has a rational RM frame after reparameterization, but not in its supplied parameter.')
