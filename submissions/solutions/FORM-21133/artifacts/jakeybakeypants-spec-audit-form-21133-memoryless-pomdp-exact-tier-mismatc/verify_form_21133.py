from fractions import Fraction as F
from itertools import product

# Tiny aliased POMDP, exact rational arithmetic only (stdlib).
# States: s0 (start), s1; terminal T (value 0). s0 and s1 emit the SAME observation 'x'.
# s0: a -> s1 (r=0), b -> T (r=-1);  s1: a -> T (r=-1), b -> T (r=+1).  gamma = 1/2.
gamma = F(1, 2)

def value_memoryless(pa):
    # pa = Prob(action a | obs x); the same randomisation is used in s0 and s1.
    pb = 1 - pa
    v1 = pa * F(-1) + pb * F(1)
    v0 = pa * (F(0) + gamma * v1) + pb * F(-1)
    return v0

# 1) best deterministic memoryless policy (exact)
det = {pa: value_memoryless(F(pa)) for pa in (0, 1)}
best_det = max(det.values())

# 2) best stochastic memoryless policy on an exact rational grid
grid = [F(k, 1000) for k in range(1001)]
best_sto_p = max(grid, key=value_memoryless)
best_sto = value_memoryless(best_sto_p)

# 3) history-dependent policy: play a at t=0, then b at t=1 (a memory/belief policy)
best_hist = gamma * F(1)

print('best deterministic memoryless value :', best_det, '=', float(best_det))
print('best stochastic memoryless value    :', best_sto, 'at p(a)=', best_sto_p, '=', float(best_sto))
print('history-dependent (optimal) value   :', best_hist, '=', float(best_hist))

# Each of three different 'optimal values' is exactly checkable with zero
# approximation, yet they differ, so an exact verifier that does not fix the
# policy class would accept contradictory 'optimal' claims.
assert best_det == F(-1, 2)
assert best_sto == F(-7, 16)
assert best_hist == F(1, 2)
assert best_det < best_sto < best_hist

# 4) An approximation-ratio claim (the actual subject of the open problem)
# cannot be verified exactly: the catalog's 'zero approximation' criterion
# only admits checking one finite instance, which brute force trivially solves.
count = sum(1 for _ in product((0, 1), repeat=2))
print('brute-force deterministic policies enumerated on this instance:', count)
print('PROOF: exact verifier is satisfiable by a trivial finite instance and is ambiguous about policy class.')
