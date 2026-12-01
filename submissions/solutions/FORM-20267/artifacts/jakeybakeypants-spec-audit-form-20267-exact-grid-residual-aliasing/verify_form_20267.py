from fractions import Fraction as F
from math import comb


def spatial_jet(x):
    # Coefficients through degree three of Q(x + h), where
    # Q(x) is the product of (5*x - i)^4 for i from zero to five.
    jet = [F(1), F(0), F(0), F(0)]
    for i in range(6):
        z = 5*x - i
        factor = [comb(4, k) * z**(4-k) * 5**k for k in range(4)]
        jet = [sum(jet[j] * factor[k-j] for j in range(k+1)) for k in range(4)]
    return jet[0], jet[1], 2*jet[2], 6*jet[3]


mid = F(1, 2)
normalizer = spatial_jet(mid)[0]
assert normalizer > 0


def perturbation_jet(t, x, amplitude):
    p, px, pxx, pxxx = (v / normalizer for v in spatial_jet(x))
    a = F(amplitude)
    return a*t*p, a*p, a*t*px, a*t*pxx, a*t*pxxx


def residual(t, x, amplitude):
    w, wt, wx, _, wxxx = perturbation_jet(t, x, amplitude)
    z = 1+x
    u = -12/z**2 + w
    ux = 24/z**3 + wx
    uxxx = 288/z**5 + wxxx
    return wt + u*ux + uxxx


grid = [F(i, 5) for i in range(6)]
# These identities imply equal initial profiles and equal endpoint
# spatial traces through order three for every time, not just grid times.
assert all(v == 0 for x in (F(0), F(1)) for v in spatial_jet(x))
assert all(perturbation_jet(F(0), x, 1)[0] == 0 for x in grid + [mid])

for a in (0, 1, 10**6):
    scores = [abs(residual(t, x, a)) for t in grid for x in grid]
    witness = residual(mid, mid, a)
    assert len(scores) == 36 and max(scores) == 0
    assert witness == F(41*a, 9)
    print(f'Amplitude {a}: exact grid maximum = {max(scores)} over {len(scores)} points; interior residual at (1/2, 1/2) = {witness}')

print('The same initial profile and endpoint traces give identical exact grid scores, while the interior residual is unbounded in the amplitude.')
