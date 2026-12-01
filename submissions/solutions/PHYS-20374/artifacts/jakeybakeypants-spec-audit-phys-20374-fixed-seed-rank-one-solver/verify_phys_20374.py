from math import sqrt
from random import Random

N = 64


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def stencil(u):
    padded = [0.0] + u + [0.0]
    return [2.0 * padded[i + 1] - padded[i] - padded[i + 2] for i in range(N)]


def solve(b):
    diagonal = [2.0] * N
    rhs = list(b)
    for i in range(1, N):
        inv = 1.0 / diagonal[i - 1]
        diagonal[i] -= inv
        rhs[i] += inv * rhs[i - 1]
    u = [0.0] * N
    u[-1] = rhs[-1] / diagonal[-1]
    for i in range(N - 2, -1, -1):
        u[i] = (rhs[i] + u[i + 1]) / diagonal[i]
    return u


def baseline(b):
    u = [0.0] * N
    for _ in range(16):
        padded = [0.0] + u + [0.0]
        u = [(b[i] + padded[i] + padded[i + 2]) / 2.0 for i in range(N)]
    return u


def residual(u, b):
    r = [x - y for x, y in zip(stencil(u), b)]
    return sqrt(dot(r, r) / dot(b, b))


def source(rng):
    return [rng.choice((-1, 1)) for _ in range(N)]


public = source(Random(20374))
cached = solve(public)
public_norm_sq = dot(public, public)


def rank_one(b):
    scale = dot(public, b) / public_norm_sq
    return [scale * x for x in cached]


public_baseline = residual(baseline(public), public)
public_solver = residual(solve(public), public)
public_rank_one = residual(rank_one(public), public)
print(f'Public seed relative residual: baseline={public_baseline:.12g}, general solver={public_solver:.12g}, rank-one={public_rank_one:.12g}')
assert public_rank_one == public_solver < 1e-10
assert public_rank_one < public_baseline

# Flip exactly half the public signs to make a valid orthogonal source.
witness = public[:N // 2] + [-x for x in public[N // 2:]]
assert dot(public, witness) == 0
reference = solve(witness)
prediction = rank_one(witness)
ref_residual = residual(reference, witness)
bad_residual = residual(prediction, witness)
difference = [x - y for x, y in zip(prediction, reference)]
relative_error = sqrt(dot(difference, difference) / dot(reference, reference))
print(f'Same-family orthogonal source: general solver residual={ref_residual:.12g}, rank-one residual={bad_residual:.12g}, rank-one relative solution error={relative_error:.12g}')
assert ref_residual < 1e-10
assert bad_residual == relative_error == 1.0

rng = Random(314159)
errors = []
for _ in range(32):
    b = source(rng)
    errors.append(residual(rank_one(b), b))
mean = sum(errors) / len(errors)
print(f'Mean rank-one residual on 32 independently generated sources: {mean:.12g}')
assert mean > 0.9
