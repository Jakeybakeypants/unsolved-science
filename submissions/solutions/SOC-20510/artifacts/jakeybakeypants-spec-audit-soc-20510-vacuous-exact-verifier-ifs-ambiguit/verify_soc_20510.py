from fractions import Fraction as F

N = 10
pts = [(F(a, N), F(b, N)) for a in range(N + 1) for b in range(N + 1 - a)]  # IFS values (mu, nu), mu+nu<=1

def neg(A):
    return (A[1], A[0])

# Definition 1 (Atanassov max/min union and intersection)
def u_mm(A, B):
    return (max(A[0], B[0]), min(A[1], B[1]))

def i_mm(A, B):
    return (min(A[0], B[0]), max(A[1], B[1]))

# Definition 2 (algebraic-sum union, also a standard IFS operation)
def u_alg(A, B):
    return (A[0] + B[0] - A[0] * B[0], A[1] * B[1])

print('grid points:', len(pts), 'pairs:', len(pts) ** 2)

# PART 1: a vacuous claim passes an 'exact, zero-approximation' check.
# De Morgan law for IFS, checked with exact rationals over the whole grid.
ok = sum(1 for A in pts for B in pts if neg(u_mm(A, B)) == i_mm(neg(A), neg(B)))
print('PART1 exact De Morgan holds on', ok, 'of', len(pts) ** 2, 'pairs')
assert ok == len(pts) ** 2
print('PART1: this is a true, exact, zero-approximation certificate that addresses no open problem; '
      'the criteria define no target, so it satisfies them.')

# PART 2: the same claim flips truth value with the unspecified operator definition.
# Closure check for definition 2
assert all(u_alg(A, B)[0] + u_alg(A, B)[1] <= 1 for A in pts for B in pts)
idem_mm = sum(1 for A in pts if u_mm(A, A) == A)
idem_alg = sum(1 for A in pts if u_alg(A, A) == A)
print('PART2 idempotence A|A==A under max/min union:', idem_mm, 'of', len(pts))
print('PART2 idempotence A|A==A under algebraic union:', idem_alg, 'of', len(pts))
diff = sum(1 for A in pts for B in pts if u_mm(A, B) != u_alg(A, B))
print('PART2 pairs where the two valid IFS unions disagree:', diff, 'of', len(pts) ** 2)
assert idem_mm == len(pts) and idem_alg < len(pts) and diff > 0
print('RESULT: an exact verifier cannot be written from the spec. Pass/fail of the same statement '
      'depends on an operator definition the spec never fixes, and trivially true identities also pass.')
