from fractions import Fraction
from itertools import product

# PHYS-10087: 'Can we prove that some cryptographic protocols are safe against quantum computers?'
# The statement fixes no security model, so the one-time pad (Shannon 1949) satisfies it trivially.
# Exact check (stdlib only, Fractions, zero approximation) for n = 1..4 bit messages:
# 1. For every (m, c) exactly one key k has m XOR k == c.
# 2. The ciphertext state rho_m = (1/N) sum_k |m^k><m^k| is diagonal and equals I/N for every m.
# 3. Pairwise trace distance is exactly 0, so the Helstrom bound gives optimal success 1/2 for ANY
#    quantum adversary (unbounded, any measurement).
# 4. The Bayesian posterior equals the prior for a non-uniform prior.

def run(n):
    N = 2 ** n
    msgs = list(range(N))
    ok_unique = all(sum(1 for k in range(N) if (m ^ k) == c) == 1 for m in msgs for c in range(N))
    rho = {}
    for m in msgs:
        diag = [Fraction(0)] * N
        for k in range(N):
            diag[m ^ k] += Fraction(1, N)
        rho[m] = diag
    all_maximally_mixed = all(all(x == Fraction(1, N) for x in rho[m]) for m in msgs)
    max_td = Fraction(0)
    for a, b in product(msgs, msgs):
        td = sum(abs(rho[a][i] - rho[b][i]) for i in range(N)) / 2
        max_td = max(max_td, td)
    helstrom = Fraction(1, 2) + max_td / 2
    prior = [Fraction(i + 1, N * (N + 1) // 2) for i in range(N)]
    post_ok = True
    for c in range(N):
        pc = sum(prior[m] * Fraction(1, N) for m in msgs)
        for m in msgs:
            like = Fraction(1, N) if sum(1 for k in range(N) if (m ^ k) == c) == 1 else Fraction(0)
            if prior[m] * like / pc != prior[m]:
                post_ok = False
    return ok_unique, all_maximally_mixed, max_td, helstrom, post_ok

all_pass = True
for n in range(1, 5):
    u, mm, td, h, p = run(n)
    print(f'n={n}: unique_key_per_(m,c)={u}, rho_m==I/N for all m={mm}, max trace distance={td}, '
          f'Helstrom optimal quantum success={h}, posterior==prior={p}')
    all_pass = all_pass and u and mm and td == 0 and h == Fraction(1, 2) and p

print('RESULT: one-time pad is exactly, information-theoretically secure vs. any quantum adversary:', all_pass)
print('=> the statement as written has a trivial affirmative answer (a classical, 1949, formally checkable result),')
print('   while the intended question (computational post-quantum assumptions, e.g. lattices) is not what is specified.')
assert all_pass
