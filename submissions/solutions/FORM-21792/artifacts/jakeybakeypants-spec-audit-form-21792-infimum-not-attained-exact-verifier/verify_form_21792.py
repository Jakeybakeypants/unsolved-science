from fractions import Fraction as F
import math

# Jordan block A = [[1/2,1],[0,1/2]], spectral radius rho = 1/2.
# Similarity T = diag(1,t) gives B = T^-1 A T = [[1/2, t],[0, 1/2]].
# Singular values of B are the square roots of the roots of
#   p(x) = x^2 - tr(B^T B) x + det(B)^2,
# with tr(B^T B) = 1/2 + t^2 and det(B)^2 = 1/16.
# Everything below is exact rational arithmetic, no numpy needed.

def p(x, t):
    return x * x - (F(1, 2) + t * t) * x + F(1, 16)

rho = F(1, 2)

print('PART 1: exact proof that sigma_max(T^-1 A T) > rho for every invertible diagonal T')
ok1 = True
for k in range(1, 40, 6):
    t = F(1, 2 ** k)
    val = p(rho * rho, t)          # equals -t^2/4 < 0
    assert val == -t * t / 4
    # p(rho^2) < 0 means rho^2 lies strictly between the two roots,
    # so sigma_max^2 > rho^2 strictly.
    ok1 = ok1 and (val < 0)
    print('  t=2^-%d  p(rho^2)=-t^2/4 <0 -> sigma_max > 1/2 strictly' % k)
assert ok1

print('PART 2: but the infimum over similarity transforms equals rho (any beta > rho is achievable)')
for beta in [F(3, 5), F(51, 100), F(501, 1000), F(5001, 10000), F(50001, 100000)]:
    t = (4 * beta * beta - 1) / (8 * beta)
    tr = F(1, 2) + t * t
    # beta^2 above both roots iff p(beta^2) > 0 and beta^2 > tr/2
    assert p(beta * beta, t) > 0 and beta * beta > tr / 2
    cond_proxy = 1 / t
    print('  beta=%s: exact t=%s gives sigma_max < beta; |T^-1| scale ~ %.3g' % (beta, t, float(cond_proxy)))

print('PART 3: so inf sigma_max = rho = 1/2 is NEVER attained (strict > in Part 1).')
print('  A finite exact witness (T, B) can only certify sigma_max <= beta for beta > rho.')
print('  The spec asks for zero-approximation verification of an unspecified claim;')
print('  a claim of the form sigma_max = rho or <= rho has no exact witness and cannot be proven by such a submission.')

print('PART 4: a float-based numeric check accepts the false claim sigma_max <= rho')
t = 1e-17
tr = 0.5 + t * t                      # rounds to 0.5 in double
disc = (tr / 2) ** 2 - 0.0625
sig_float = math.sqrt(tr / 2 + math.sqrt(max(disc, 0.0)))
print('  float sigma_max =', repr(sig_float), ' float claims sigma_max <= 0.5 :', sig_float <= 0.5)
te = F(1, 10 ** 17)
exact_gap = p(rho * rho, te)
print('  exact p(rho^2) =', exact_gap, '< 0 -> sigma_max > 1/2 truly')
assert sig_float <= 0.5 and exact_gap < 0
print('PROOF COMPLETE: the infimum is not attained, and float verification accepts a false rho-bound.')
