import math

# Pure-stdlib demonstration: finite exact computation cannot discriminate any Linnik exponent L.
N = 300000
D = 1200

sieve = bytearray([1]) * (N + 1)
sieve[0] = sieve[1] = 0
for i in range(2, int(N ** 0.5) + 1):
    if sieve[i]:
        sieve[i * i::i] = bytearray(len(range(i * i, N + 1, i)))
primes = [i for i in range(2, N + 1) if sieve[i]]

def phi(n):
    return sum(1 for a in range(1, n + 1) if math.gcd(a, n) == 1)

P = {}  # P[d] = max over coprime a of least prime p(a,d) with p = a mod d
for d in range(3, D + 1):
    need = phi(d)
    seen = set()
    last = None
    for p in primes:
        r = p % d
        if math.gcd(r, d) != 1:
            continue
        if r not in seen:
            seen.add(r)
            last = p
            if len(seen) == need:
                break
    if len(seen) != need:
        raise RuntimeError('sieve too small for d=%d' % d)
    P[d] = last

maxP = max(P.values())
worst_d = max(P, key=lambda d: math.log(P[d]) / math.log(d))
max_exp = math.log(P[worst_d]) / math.log(worst_d)
print('Computed exact worst-case least prime P(d) for every modulus 3 <= d <= %d' % D)
print('max_d P(d) = %d' % maxP)
print('largest observed exponent log P(d)/log d = %.4f at d=%d (P=%d)' % (max_exp, worst_d, P[worst_d]))
print()
print('Every claimed pair (L, C) below is an exact-verified true statement on the finite range')
print('(P(d) <= C*d^L for all 3<=d<=%d), including absurd exponents:' % D)
all_ok = True
for L in [0.0, 0.01, 0.1, 0.5, 1.0, 1.5, 2.0, 5.0]:
    C = max(P[d] / d ** L for d in P)
    ok = all(P[d] <= C * d ** L * (1 + 1e-12) for d in P)
    all_ok = all_ok and ok
    print('  L=%-5s  minimal C = %12.4f   finite check passes: %s' % (L, C, ok))
print()
print('L=0 claims p(a,d) <= %.1f for all d (false asymptotically, since p(a,d) > d for a=-1 mod d infinitely often by Dirichlet/PNT-type growth),' % maxP)
print('yet it passes the finite exact check identically to the true L=5 (Xylouris) or conjectured L=1+eps.')
print('Finite exact_numeric_verifier output is therefore independent of L: verification is vacuous.')
print('ALL_FINITE_CLAIMS_PASS =', all_ok)
