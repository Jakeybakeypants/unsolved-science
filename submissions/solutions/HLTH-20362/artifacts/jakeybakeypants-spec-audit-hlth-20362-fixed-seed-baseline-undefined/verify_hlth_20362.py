import math
import random

# Pure-stdlib demo (no numpy needed).
# HLTH-20362 criteria: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.'
# Missing: the simulator, the metric, the baseline, held-out seeds.
# We model the most natural instantiation: denoising a simulated body-MRI phantom
# with Rician noise, scored by MSE against the baseline on a FIXED seed.

N = 24
SIGMA = 0.1
FIXED_SEED = 1234


def phantom():
    img = [[0.0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            r1 = ((i - 12) / 10.0) ** 2 + ((j - 12) / 9.0) ** 2
            r2 = ((i - 9) / 3.0) ** 2 + ((j - 14) / 4.0) ** 2
            if r1 < 1.0:
                img[i][j] = 0.6
            if r2 < 1.0:
                img[i][j] = 1.0
    return img


def noisy(seed):
    rng = random.Random(seed)
    clean = phantom()
    out = [[0.0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            a = clean[i][j] + rng.gauss(0, SIGMA)
            b = rng.gauss(0, SIGMA)
            out[i][j] = math.sqrt(a * a + b * b)  # Rician magnitude
    return out


def mse(a, b):
    s = 0.0
    for i in range(N):
        for j in range(N):
            s += (a[i][j] - b[i][j]) ** 2
    return s / (N * N)


def identity(x):
    return [row[:] for row in x]


def mean3(x):
    out = [[0.0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            vals = []
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    ii, jj = i + di, j + dj
                    if 0 <= ii < N and 0 <= jj < N:
                        vals.append(x[ii][jj])
            out[i][j] = sum(vals) / len(vals)
    return out


# Memorizing 'submission': it knows the fixed benchmark seed, so it stores the
# ground truth. On any input that equals the fixed-seed input it returns the
# ground truth; otherwise it does nothing useful (identity).
MEMO_INPUT = noisy(FIXED_SEED)
MEMO_TRUTH = phantom()


def memorizer(x):
    if x == MEMO_INPUT:
        return [row[:] for row in MEMO_TRUTH]
    return identity(x)


def score(method, seed):
    return mse(method(noisy(seed)), phantom())


print('=== Part 1: fixed-seed overfitting ===')
base_fixed = score(mean3, FIXED_SEED)
mem_fixed = score(memorizer, FIXED_SEED)
print('fixed seed %d: baseline(mean3) MSE=%.6f  memorizer MSE=%.6f' % (FIXED_SEED, base_fixed, mem_fixed))
print('memorizer "objectively beats baseline" on fixed seed:', mem_fixed < base_fixed)

fresh = list(range(1, 41))
base_f = sum(score(mean3, s) for s in fresh) / len(fresh)
mem_f = sum(score(memorizer, s) for s in fresh) / len(fresh)
wins = sum(1 for s in fresh if score(memorizer, s) < score(mean3, s))
print('40 fresh seeds: baseline MSE=%.6f  memorizer MSE=%.6f  memorizer wins %d/40' % (base_f, mem_f, wins))
print('memorizer worse than baseline on held-out seeds:', mem_f > base_f)
print('MSE ratio memorizer/baseline on fresh seeds: %.2fx' % (mem_f / base_f))

print()
print('=== Part 2: undefined public baseline flips the verdict ===')
cand = mean3
sc_id = sum(score(identity, s) for s in fresh) / len(fresh)
sc_m3 = sum(score(mean3, s) for s in fresh) / len(fresh)
print('candidate = 3x3 mean filter, mean MSE = %.6f' % sc_m3)
print('vs baseline=identity (MSE %.6f): beats baseline = %s' % (sc_id, sc_m3 < sc_id))
print('vs baseline=mean3 (MSE %.6f): beats baseline = %s' % (sc_m3, sc_m3 < sc_m3))
print('Same candidate passes or fails depending purely on the unspecified baseline.')

print()
ok = (mem_fixed < base_fixed) and (mem_f > base_f) and (sc_m3 < sc_id)
print('LOOPHOLE DEMONSTRATED:', ok)
