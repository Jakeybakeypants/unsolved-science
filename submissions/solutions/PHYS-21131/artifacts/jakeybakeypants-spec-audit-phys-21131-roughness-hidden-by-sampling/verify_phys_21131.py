from math import fsum, isclose, pi, sin, sqrt

N = 32
L_UM = 1000.0
BASE_NM = 100.0
HIDDEN_NM = 1000.0


def profiles(j, count):
    # x/L = j/count. Integer phase reduction preserves exact grid zeros.
    base = BASE_NM * sin(2 * pi * j / count)
    hidden = HIDDEN_NM * sin(2 * pi * ((N * j) % count) / count)
    return base, base + hidden


def rq(values):
    mean = fsum(values) / len(values)
    return sqrt(fsum((v - mean) ** 2 for v in values) / len(values))


coarse_a, coarse_b = map(tuple, zip(*(profiles(j, N) for j in range(N))))
coarse_delta = max(abs(a - b) for a, b in zip(coarse_a, coarse_b))
sampled_rq = rq(coarse_a)

# Over one full period both profiles have zero mean. Their distinct sine
# harmonics are orthogonal, so their continuous mean squares add exactly.
true_a = BASE_NM / sqrt(2)
true_b = sqrt((BASE_NM ** 2 + HIDDEN_NM ** 2) / 2)
ratio = true_b / true_a
relative_error_floor = (true_b - true_a) / (true_b + true_a)

# A second grid offset by one quarter of the coarse pitch sees the null mode.
shifted = [profiles(4 * j + 1, 4 * N) for j in range(N)]
shifted_delta = max(abs(a - b) for a, b in shifted)

assert coarse_a == coarse_b
assert sampled_rq == rq(coarse_b)
assert isclose(sampled_rq, true_a, rel_tol=1e-12)
assert ratio > 10
assert relative_error_floor > 0.81
assert isclose(shifted_delta, HIDDEN_NM, rel_tol=1e-12)

print(f'Coarse grid: {N} points over {L_UM:g} um, pitch {L_UM / N:g} um')
print(f'Maximum difference in coarse observations: {coarse_delta:g} nm')
print(f'Sampled Rq on both profiles: {sampled_rq:.6f} nm')
print(f'Continuous Rq: {true_a:.6f} versus {true_b:.6f} nm ({ratio:.6f}x)')
print(f'Any common Rq estimate has at least {100 * relative_error_floor:.2f}% relative error on one profile')
print(f'Quarter-pitch offset exposes a {shifted_delta:.3f} nm height difference')
