from fractions import Fraction as Q


def mul(u, v):
    out = [0] * (len(u) + len(v) - 1)
    for j, a in enumerate(u):
        for k, c in enumerate(v):
            out[j + k] += a * c
    return tuple(out)


def subtract(u, v):
    return tuple(a - c for a, c in zip(u, v))


def add(u, v):
    return tuple(a + c for a, c in zip(u, v))


# Equation: derivative of x(t) - p*x(t-1), plus q*x(t-1), equals zero.
# Its exponential characteristic equation is z*(exp(z)-p)+q=0.
# Set b=log(256), w=2*pi+atan(3/4), p=(4*w-3*b)/(1280*w),
# and q=3*(b*b+w*w)/(1280*w). At z=-b+i*w, exp(z)=(4+3*i)/1280.
# Thus 1280*w*(exp(z)-p)=3*b+3*i*w.
# Linear polynomials are stored in (b,w) order; products in (b*b,b*w,w*w) order.
z_real, z_imag = (-1, 0), (0, 1)
d_real, d_imag = (3, 0), (0, 3)
real = add(subtract(mul(z_real, d_real), mul(z_imag, d_imag)), (3, 0, 3))
imag = add(mul(z_real, d_imag), mul(z_imag, d_real))
assert real == imag == (0, 0, 0)
print('Exact scaled characteristic residual, real and imaginary:', real, imag)

# At t=k*pi/w, exp(-b*t)*cos(w*t) has sign (-1)^k.
# The same identity applies for every nonnegative integer k.
signs = [(-1)**k for k in range(1001)]
changes = sum(a != c for a, c in zip(signs, signs[1:]))
assert changes == 1000
print('Exact alternating-sign witness:', changes, 'sign changes across', len(signs), 'samples')

# Integrating 1/x on [1,2] gives 1/2 < log(2) < 3/4 (the upper
# bound is the trapezoid bound by strict convexity), hence 4 < b < 6.
# Using 3 < pi < 22/7 and 0 < atan(3/4) < 3/4 gives 6 < w < 8.
# The bounds below use only rationals. In particular, 4*w-3*b > 0.
b_hi, w_lo, w_hi = 6, 6, 8
assert 4*w_lo - 3*b_hi > 0
p_hi = Q(4, 1280)
q_lo = Q(3*w_lo, 1280)
q_hi = Q(3, 1280) * (Q(b_hi*b_hi, w_lo) + w_hi)

# For real exponent -a the characteristic residual is F(a).
# F(0)=q and F(log(2))=q-log(2)*(1/2-p).
f_at_log2_hi = q_hi - Q(1, 2)*(Q(1, 2)-p_hi)
assert 0 < p_hi < Q(1, 2) and q_lo > 0 and f_at_log2_hi < 0
print('Exact bounds: 0 < p <', p_hi, '; F(0) >', q_lo, '; F(log(2)) <', f_at_log2_hi)
print('Continuity gives a real root a in (0, log(2)): exp(-a*t) has zero sign changes for all real t.')
print('Same equation: an oscillatory solution exists, but not every nonzero solution oscillates.')
