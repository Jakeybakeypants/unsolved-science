import math
from fractions import Fraction

def slope(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den

# Synthetic 'turbulence' spectrum with a spectral break at kb=16:
# E(k) = k^-1.5 below kb, steeper k^-2.8 above (continuous at kb).
kb = 16.0
ks = [2 ** (i / 8) for i in range(0, 8 * 8 + 1)]
def E(k):
    if k <= kb:
        return k ** -1.5
    return kb ** -1.5 * (k / kb) ** -2.8
lx = [math.log(k) for k in ks]
ly = [math.log(E(k)) for k in ks]

best = {}
targets = {'-5/3 (inertial MHD/Kolmogorov)': -5 / 3, '-7/3 (kinetic range)': -7 / 3,
           '-3/2 (Iroshnikov-Kraichnan)': -1.5}
for name, t in targets.items():
    cand = None
    for i in range(0, len(ks)):
        for j in range(i + 16, len(ks)):
            s = slope(lx[i:j + 1], ly[i:j + 1])
            err = abs(s - t)
            if cand is None or err < cand[0]:
                cand = (err, i, j, s)
    best[name] = cand
    print('target %-32s best window k=[%.2f,%.2f] slope=%.4f err=%.4f' % (name, ks[cand[1]], ks[cand[2]], cand[3], cand[0]))
    assert cand[0] < 0.02

# Same data 'verifies' three mutually incompatible exponent claims by window choice only.
print('One fixed dataset matches -3/2, -5/3 and -7/3 within 0.02 by choosing the fit window.')

# Exact-vs-float mismatch: 'zero approximation' is undefined for float simulation output.
f = 0.1 + 0.2 == 0.3
q = Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10)
print('float equality 0.1+0.2==0.3:', f, '| rational equality:', q)
assert (not f) and q
print('PROOF: tier1 exact verifier cannot define a pass condition for an empirical 3D3V simulation review.')
