from fractions import Fraction as Q

# On CP^1 let omega be the Fubini-Study form and normalize its
# volume measure to mass one. For n a positive integer use the path
# u(t,z) = log((1 + exp(2*n*t)*abs(z)**2)/(1 + abs(z)**2)) - n*t.
# The form omega + ddbar u is the pullback by z -> exp(n*t)*z.
# On the complex strip w with real part t the total form is pulled
# back by (w,z) -> exp(n*w)*z, of complex rank one. The subtracted
# term -n*t is pluriharmonic. Thus the path is a smooth homogeneous
# Monge-Ampere geodesic and is length minimizing for d1.
# Put x = exp(2*n*t)*abs(z)**2/(1 + exp(2*n*t)*abs(z)**2).
# The normalized radial volume is dx on [0,1], and du/dt = n*(2*x-1).
# Exact integration below gives both the Aubin-Mabuchi derivative
# and the d1 speed. The speed is independent of t, so it equals the
# endpoint distance. The Mabuchi derivative is zero because every
# metric on the path is a pullback of the same constant-curvature
# metric. The endpoints are in the same connected automorphism orbit
# in the Aubin-Mabuchi zero slice, so their quotient distance is zero.


def affine_integral(a, b, lo, hi):
    return a * (hi**2 - lo**2) / 2 + b * (hi - lo)


def exact_observables(n):
    a, b = Q(2*n), Q(-n)
    zero, one = Q(0), Q(1)
    root = -b/a
    left = affine_integral(a, b, zero, root)
    right = affine_integral(a, b, root, one)
    am_derivative = left + right
    assert am_derivative == 0
    return right - left, Q(0), Q(0)


for slope, offset in ((Q(1), Q(0)), (Q(1, 1000), Q(100)), (Q(1, 10**12), Q(10**12))):
    # Test the coercive bound M(u) >= slope * distance - offset.
    threshold = 2 * offset / slope
    n = threshold.numerator // threshold.denominator + 1
    raw, quotient, mabuchi = exact_observables(n)
    assert raw == Q(n, 2)
    raw_rhs = slope * raw - offset
    quotient_rhs = slope * quotient - offset
    assert mabuchi < raw_rhs and mabuchi >= quotient_rhs
    print(f'slope={slope}, offset={offset}, n={n}: M={mabuchi}, d1={raw}, quotient_d1={quotient}')
    print(f'  raw bound fails: M < {raw_rhs}; quotient bound holds on this witness: M >= {quotient_rhs}')
print('The witness rule works for every positive rational slope and nonnegative rational offset; unbounded d1 rules out real constants as well.')
