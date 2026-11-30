import math

NS = list(range(3, 21))
A_MAX = 400
Q_MAX = 400
SQ = set(i * i for i in range(0, int(math.isqrt(A_MAX + Q_MAX * 21)) + 2))


def search(q_max, coprime=True, a_min=0, zero_is_square=True, a_max=A_MAX):
    best = {n: 0 for n in NS}
    for q in range(1, q_max + 1):
        for a in range(a_min, a_max + 1):
            if coprime and math.gcd(a, q) != 1:
                continue
            cnt = 0
            t = a
            for n in range(1, 21):
                if t in SQ and (zero_is_square or t != 0):
                    cnt += 1
                if n >= 3 and cnt > best[n]:
                    best[n] = cnt
                t += q
    return best


A = search(Q_MAX)                          # gcd(a,q)=1, a>=0, 0 is a square
B = search(Q_MAX, a_min=1)                 # gcd(a,q)=1, a>=1
C = search(Q_MAX, coprime=False)           # no gcd condition
E = search(Q_MAX, zero_is_square=False)    # 0 not a square
# D: q = 0 allowed (constant progression a=1): every term is a square
D = {n: n for n in NS}
# Search-window dependence: same reading, small difference window
W = search(10)

print("Q(N) under different readings of the unstated conjecture (a<=%d, q<=%d)" % (A_MAX, Q_MAX))
print("N : coprime,a>=0 | coprime,a>=1 | no-gcd | 0-not-square | q=0 allowed | window q<=10")
for n in (3, 4, 5, 8, 10, 15, 20):
    print("%2d: %9d | %11d | %6d | %12d | %12d | %10d" % (n, A[n], B[n], C[n], E[n], D[n], W[n]))

assert D[20] == 20
assert W[3] < A[3] == 3   # window q<=10 finds only 2 squares in 3 terms; q=24 (1,25,49) gives 3
print()
print("q=0 reading: Q(20) = %d (all terms square) vs coprime reading Q(20) = %d" % (D[20], A[20]))
print("Finite window q<=10 reports Q(3)=%d, true value with q=24 is %d -> finite searches are not evidence" % (W[3], A[3]))
print("Readings differing at some N: A!=B: %s, A!=C: %s, A!=E: %s" % (
    any(A[n] != B[n] for n in NS), any(A[n] != C[n] for n in NS), any(A[n] != E[n] for n in NS)))
print("Conclusion: the spec states no formula/hypotheses; the 'exact numeric' verifier can only check finitely many N, and the answer depends on unstated conventions.")
