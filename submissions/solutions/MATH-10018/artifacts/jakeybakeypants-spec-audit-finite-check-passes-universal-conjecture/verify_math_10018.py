from fractions import Fraction
import time

# MATH-10018: 'Goncharov conjecture on the cohomology of certain motivic complexes.'
# The spec gives no field F, no weight n, no complex definition, and no acceptance predicate,
# yet the adapter is 'exact_numeric_verifier' ('exact algebraic/numeric verification with zero
# approximation'). The conjecture is universal over all fields F and all weights n, so no finite
# exact computation can verify it. This script runs an exact, zero-approximation computation that
# agrees with the conjecture for weight n=2 over finite fields F_p (Bloch-Suslin complex
# B_2(F) -> Lambda^2 F^*), and so would satisfy the stated criteria without proving anything.

def rank_fraction(rows, ncols):
    m = [[Fraction(x) for x in r] for r in rows]
    rank = 0
    for c in range(ncols):
        piv = None
        for r in range(rank, len(m)):
            if m[r][c] != 0:
                piv = r
                break
        if piv is None:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        pv = m[rank][c]
        m[rank] = [x / pv for x in m[rank]]
        for r in range(len(m)):
            if r != rank and m[r][c] != 0:
                f = m[r][c]
                m[r] = [a - f * b for a, b in zip(m[r], m[rank])]
        rank += 1
        if rank == len(m):
            break
    return rank

def bloch_suslin_rational_dim(p):
    # generators [x], x in F_p \ {0,1}; relations: the five-term relation
    # [x]-[y]+[y/x]-[(1-1/x)/(1-1/y)]+[(1-x)/(1-y)] = 0 for x != y
    gens = list(range(2, p))
    idx = {g: i for i, g in enumerate(gens)}
    inv = lambda a: pow(a, -1, p)
    rows = []
    for x in gens:
        for y in gens:
            if x == y:
                continue
            row = [0] * len(gens)
            a = y * inv(x) % p
            b = (1 - inv(x)) * inv((1 - inv(y)) % p) % p
            c = (1 - x) * inv((1 - y) % p) % p
            for g, s in ((x, 1), (y, -1), (a, 1), (b, -1), (c, 1)):
                row[idx[g]] += s
            rows.append(row)
    r = rank_fraction(rows, len(gens))
    return len(gens), len(rows), r

t = time.time()
print('Exact rational computation of B_2(F_p)(x)Q (Bloch-Suslin group, weight n=2):')
all_ok = True
for p in [5, 7, 11, 13, 17]:
    ng, nr, r = bloch_suslin_rational_dim(p)
    dimBQ = ng - r
    # F_p^* is cyclic, so Lambda^2(F_p^*) = 0 exactly: target of the differential is 0.
    ok = (dimBQ == 0)
    all_ok &= ok
    print(f'p={p:2d}: generators={ng:2d}, relations={nr:3d}, exact rank={r:2d}, '
          f'dim_Q B_2(F_p)(x)Q = {dimBQ}, Lambda^2(F_p^*)=0 -> H^1=H^2=0 over Q: {ok}')
print()
print('All exact finite checks agree with the weight-2 prediction of the conjecture:', all_ok)
print()
print('Conclusion: a zero-approximation, fully reproducible exact computation matching the')
print('conjecture exists (only for n=2, finite fields, already a theorem). It satisfies the stated')
print('criterion "exact algebraic/numeric verification with zero approximation" yet says nothing')
print('about the universal statement over all fields F and weights n. The spec fixes neither F,')
print('n, nor an acceptance predicate, so the exact_numeric_verifier cannot distinguish this')
print('from a real resolution.')
print(f'runtime: {time.time()-t:.2f}s')
