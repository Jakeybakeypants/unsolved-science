from fractions import Fraction as F

# Exact dipole flux-tube volume per unit flux: V/Phi = (L^4 R/B0) * Int cos^7(lat) dlat
# over [-pi/2, pi/2]. Wallis: Int cos^n over that range, n odd = 2 * prod((n-1)/n * ...)
def wallis_odd(n):
    r = F(2)
    k = n
    while k > 1:
        r *= F(k - 1, k)
        k -= 2
    return r

I7 = wallis_odd(7)
assert I7 == F(32, 35)
print('exact integral cos^7 =', I7)

def exact_verifier(claim):
    # Mimics 'exact algebraic/numeric verification with zero approximation':
    # only checks internal rational self-consistency t = N / flux, N = n * V.
    L = F(claim['L'])
    vol = L**4 * I7
    n = F(claim['density'])
    flux = F(claim['flux'])
    t = n * vol / flux
    return t == F(claim['refill_time'])

# Two physically incompatible refilling claims for the same L-shell, both 'exactly verified'.
L = 4
vol = F(L)**4 * I7
claims = []
for dens, flux in [(F(10), F(10**8)), (F(1000), F(10**8))]:
    t = dens * vol / flux
    claims.append({'L': L, 'density': dens, 'flux': flux, 'refill_time': t})

results = [exact_verifier(c) for c in claims]
for c, r in zip(claims, results):
    print('density', c['density'], 'refill_time', float(c['refill_time']), 'PASSES exact verifier:', r)

ratio = claims[1]['refill_time'] / claims[0]['refill_time']
print('refill-time ratio between two accepted claims:', ratio)
assert all(results) and ratio == 100
# A trivial tautology also passes, with no link to observed refilling or any source-paper open question.
print('Both contradictory claims accepted: tier1_formal/exact_numeric_verifier has no target, so it cannot discriminate.')
