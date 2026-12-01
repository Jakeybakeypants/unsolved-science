import math, time

T0 = time.time()
SMALL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]

def is_prime(n):
    if n < 2:
        return False
    for p in SMALL:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in SMALL:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def rho(n):
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        x = y = 2
        d = 1
        f = lambda v: (v * v + c) % n
        while d == 1:
            x = f(x)
            y = f(f(y))
            d = math.gcd(abs(x - y), n)
        if d != n:
            return d
        c += 1

def factor(n, out=None):
    if out is None:
        out = []
    if n == 1:
        return out
    if is_prime(n):
        out.append(n)
        return out
    for p in SMALL:
        if n % p == 0:
            out.append(p)
            return factor(n // p, out)
    d = rho(n)
    factor(d, out)
    factor(n // d, out)
    return out

def euclid_mullin(nterms, pick):
    a = [2]
    P = 2
    while len(a) < nterms:
        fs = factor(P + 1)
        p = pick(fs)
        a.append(p)
        P *= p
    return a

first = euclid_mullin(9, min)   # smallest prime factor (standard Euclid-Mullin)
second = euclid_mullin(8, max)  # largest prime factor (second Euclid-Mullin)

print('First  (min prime factor):', first)
print('Second (max prime factor):', second)

# 1806 + 1 = 1807 = 13 * 139: the two variants diverge at index 5
assert first[:4] == second[:4] == [2, 3, 7, 43]
assert 1807 == 13 * 139
assert first[4] == 13 and second[4] == 139
print('Both sequences agree on a1..a4 = 2,3,7,43 and diverge at a5: 13 vs 139')

for q in (5, 13):
    f_idx = first.index(q) + 1 if q in first else None
    s_idx = second.index(q) + 1 if q in second else None
    print('prime %d: index in first=%s, index in second prefix=%s' % (q, f_idx, s_idx))

assert 5 in first and 13 in first
assert 5 not in second and 13 not in second

print()
print('The statement "Does every prime appear in THE Euclid-Mullin sequence?" does not')
print('say which recurrence. For the max-prime-factor variant the answer is a known NO')
print('(Cox & van der Poorten 2008; Booker 2012: infinitely many primes are omitted),')
print('while for the min-prime-factor variant it is open. A "verified" submission can')
print('therefore pick the variant it can settle. The spec also fixes no a1 and no')
print('answer format. A finite exact check of %d / %d terms cannot decide a universal' % (len(first), len(second)))
print('statement, yet the exact_numeric_verifier criteria accept "exact numeric verification".')
print('elapsed: %.2fs' % (time.time() - T0))
