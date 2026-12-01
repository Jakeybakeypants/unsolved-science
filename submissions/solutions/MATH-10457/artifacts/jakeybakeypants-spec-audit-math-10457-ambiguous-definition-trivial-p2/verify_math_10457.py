import math

def sieve(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b'\x00\x00'
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]

def mm(A, B, m):
    return ((A[0]*B[0] + A[1]*B[2]) % m, (A[0]*B[1] + A[1]*B[3]) % m,
            (A[2]*B[0] + A[3]*B[2]) % m, (A[2]*B[1] + A[3]*B[3]) % m)

def U(n, a, m):
    # Lucas sequence U_n(P=a, Q=-1) mod m: U_0=0, U_1=1, U_{k+1}=a*U_k+U_{k-1}
    R = (1, 0, 0, 1)
    M = (a % m, 1, 1, 0)
    while n:
        if n & 1:
            R = mm(R, M, m)
        M = mm(M, M, m)
        n >>= 1
    return R[1] % m

def kron(D, p):
    if p == 2:
        if D % 2 == 0:
            return 0
        return 1 if D % 8 in (1, 7) else -1
    r = pow(D % p, (p - 1) // 2, p)
    return 0 if r == 0 else (1 if r == 1 else -1)

def is_LW(a, p, n_override=None):
    D = a * a + 4
    n = p - kron(D, p) if n_override is None else n_override
    return U(n, a, p * p) == 0

primes = sieve(3000)

print('=== 1. Statement never defines "Lucas-Wieferich prime" ===')
print('Standard reading: p^2 | U_{p-(D/p)}(a,-1), D=a^2+4, (D/p) Kronecker symbol.')

print('\n=== 2. Degenerate prime p=2 (Kronecker (D/2)=0 when a even) ===')
two_ok = [a for a in range(1, 201) if is_LW(a, 2)]
print('a<=200 for which p=2 is Lucas-Wieferich:', two_ok[:12], '... count', len(two_ok))
assert all(a % 4 == 0 for a in two_ok)
assert two_ok == [a for a in range(1, 201) if a % 4 == 0]
print('=> p=2 is "Lucas-Wieferich" for EVERY a = 0 mod 4 (U_2 = a), never for other a.')
print('A verifier asking "exhibit a Lucas-Wieferich prime for (a,-1)" is trivially satisfied')
print('for infinitely many a with no real content; whether 2 counts is unspecified.')

print('\n=== 3. Ramified primes p | D: convention changes the answer set ===')
c_p = c_pm = c_pp = tot = 0
for a in range(1, 41):
    D = a * a + 4
    for p in primes:
        if p > 2 and D % p == 0:
            tot += 1
            c_p += is_LW(a, p, p)
            c_pm += is_LW(a, p, p - 1)
            c_pp += is_LW(a, p, p + 1)
print('odd ramified (a,p) pairs, a<=40:', tot)
print('  p^2 | U_p     :', c_p, '(provably 0: U_p = p*a^(p-1)/2^(p-1) mod p^2)')
print('  p^2 | U_{p-1} :', c_pm)
print('  p^2 | U_{p+1} :', c_pp)

print('\n=== 4. Sanity vs known cases (primes < 3000) ===')
for a in (1, 2, 3, 4, 5, 6):
    print('a=%d:' % a, [p for p in primes if is_LW(a, p)])
print('a=2, p=1546463 (known Pell-Wieferich):', is_LW(2, 1546463))
print('a=1 (Wall-Sun-Sun) has none below 3000; none are known at all.')

print('\n=== 5. Verifier mismatch ===')
print('Question is about INFINITELY many primes for each a (and the quantifier "for any given a"')
print('is ambiguous: for all a vs. fixed a). An exact_numeric_verifier can only check finitely')
print('many primes, so any finite list of examples is "exact" yet cannot certify infinitude;')
print('only a Lean/Coq proof can, and no formal statement/definition is supplied.')
