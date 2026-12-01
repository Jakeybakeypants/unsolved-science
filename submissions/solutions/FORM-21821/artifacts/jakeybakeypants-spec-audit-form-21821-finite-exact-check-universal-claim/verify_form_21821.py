import random, time

def det_int(M):
    n = len(M)
    A = [row[:] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = None
            for i in range(k + 1, n):
                if A[i][k] != 0:
                    sw = i
                    break
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]

def fib(n):
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return a  # fib(1)=1, fib(2)=1, fib(3)=2 ...

def exhaustive_max(n):
    best = 0
    for bits in range(1 << (n * n)):
        M = [[(bits >> (i * n + j)) & 1 for j in range(n)] for i in range(n)]
        d = abs(det_int(M))
        if d > best:
            best = d
    return best

def climb_max(n, seconds, seed=1):
    rng = random.Random(seed)
    best = 0
    bestM = None
    t0 = time.time()
    while time.time() - t0 < seconds:
        M = [[rng.randint(0, 1) for _ in range(n)] for _ in range(n)]
        cur = abs(det_int(M))
        improved = True
        while improved:
            improved = False
            for i in range(n):
                for j in range(n):
                    M[i][j] ^= 1
                    d = abs(det_int(M))
                    if d > cur:
                        cur = d
                        improved = True
                    else:
                        M[i][j] ^= 1
        if cur > best:
            best = cur
            bestM = [r[:] for r in M]
        if best >= fib(n + 1) + 1 and n >= 6:
            break
    return best, bestM

print('Conjecture C (universal): max det of n x n 0/1 matrix == Fibonacci F(n+1) for all n')
print('A finite exact-integer verifier (zero approximation) would accept C on small cases:')
for n in range(1, 5):
    m = exhaustive_max(n)
    print(' n=%d exhaustive max det=%d  F(n+1)=%d  match=%s' % (n, m, fib(n + 1), m == fib(n + 1)))
b5, _ = climb_max(5, 0.8)
print(' n=5 search max det=%d  F(6)=%d  match=%s' % (b5, fib(6), b5 == fib(6)))
b6, M6 = climb_max(6, 2.5)
print(' n=6 found det=%d  F(7)=%d' % (b6, fib(7)))
if M6:
    print(' witness matrix:', M6)
    print(' recomputed exact det =', det_int(M6))
print('C passes every exact check for n<=5 but is FALSE at n=6' if b6 > fib(7) else 'search did not exceed F(7) in time budget')
print('Hence exact_numeric_verifier on finitely many instances cannot certify a universal determinantal inequality; tier1_formal needs a proof checker.')
