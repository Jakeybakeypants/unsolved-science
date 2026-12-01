from fractions import Fraction as F

# Reduced Planck units, e-fold time, and absorbing endpoints at x = +/- a.
# V(phi) = V0 exp(-alpha phi^2/2), V0 = 24 pi^2 eps, x = phi/sqrt(eps).
# The stipulated stochastic slow-roll generator is L = d(x) D^2 + alpha x D,
# where d(x) = exp(-alpha eps x^2/2) and D denotes differentiation in x.
# Put I' = alpha x/d(x). The Dirichlet decay rate lambda is the infimum of
# the quotient with numerator integral of u'^2 + Q u^2 and denominator
# integral of u^2/d(x), where Q = I''/2 + (I')^2/4. This follows by writing
# L in divergence form and then changing the trial function to exp(-I/2) u.

alpha = F(1, 2)
eps = F(1, 1000000)
cprime = F(49, 100)

def inverse_diffusion_bound(a):
    z = alpha * eps * a*a / 2
    assert 0 <= z < 1
    return 1 / (1 - z)  # exp(z) <= 1/(1-z) by the power series

narrow = F(1, 2)
wide = F(2)
assert alpha*alpha*eps*wide*wide - alpha <= -cprime

# Q >= alpha/2. Dirichlet Poincare on [-a,a] and pi > 3 give a lower bound.
b = inverse_diffusion_bound(narrow)
lambda_lower = (F(9, 4) / (narrow*narrow) + alpha/2) / b

# For the upper bound use u = 1 - (x/a)^2. Exact integration gives
# integral(u'^2)/integral(u^2) = 5/(2a^2) and
# integral(x^2 u^2)/integral(u^2) = a^2/7. The weighted norm is at least
# the unweighted norm; bound I'' and (I')^2 using 1/d <= b.
a = wide
b = inverse_diffusion_bound(a)
lambda_upper = F(5, 2)/(a*a) + alpha*b*(1 + alpha*eps*a*a)/2 + (alpha*b)**2*a*a/28

narrow_growth_upper = 3 - lambda_lower
wide_growth_lower = 3 - lambda_upper
assert narrow_growth_upper < -6
assert wide_growth_lower > 2
print(f'Same potential and diffusion; V"(0)/V(0) = {-alpha}.')
print(f'Both domains satisfy V"/V <= -{cprime} throughout.')
print(f'Absorbing half-width {narrow}: volume growth exponent <= {narrow_growth_upper} < -6.')
print(f'Absorbing half-width {wide}: volume growth exponent >= {wide_growth_lower} > 2.')
print('Only the absorbing exit location changed; all bounds are exact rationals.')
