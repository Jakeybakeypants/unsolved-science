from collections import Counter
from fractions import Fraction

N = 8
SEEDS = 1 << (N - 1)


def parity(x):
    return x.bit_count() % 2


def denoise(x, condition, seed, start, stop):
    for i in range(start, stop):
        bit = (seed >> i) & 1 if i < N - 1 else parity(x) ^ condition
        x |= bit << i
    return x


def sampler(condition, seed, stages):
    x, start, calls = 0, 0, 0
    for stop in stages:
        x = denoise(x, condition, seed, start, stop)
        start = stop
        calls += 1
    assert start == N
    return x, calls


def laws(stages, flip=0):
    hist = [Counter(), Counter()]
    counts = set()
    for c in (0, 1):
        for seed in range(SEEDS):
            x, calls = sampler(c ^ flip, seed, stages)
            hist[c][x] += 1
            counts.add(calls)
    assert len(counts) == 1
    return hist, counts.pop()


def tv(a, b):
    na, nb = sum(a.values()), sum(b.values())
    return sum(abs(Fraction(a[x], na) - Fraction(b[x], nb)) for x in a.keys() | b.keys()) / 2


def project(hist, omitted):
    result = Counter()
    for x, count in hist.items():
        result[x & ~(1 << omitted)] += count
    return result


target = [Counter(x for x in range(1 << N) if parity(x) == c) for c in (0, 1)]
baseline, base_calls = laws(range(1, N + 1))
good, good_calls = laws((N,))
bad, bad_calls = laws((N,), flip=1)
assert baseline == good == target
assert (base_calls, good_calls, bad_calls) == (8, 1, 1)
pooled = target[0] + target[1]
assert pooled == Counter(range(1 << N))
assert good[0] + good[1] == bad[0] + bad[1] == pooled
projections = [tv(project(bad[c], i), project(target[c], i)) for c in (0, 1) for i in range(N)]
assert len(projections) == 16 and max(projections) == 0
for name, hist, calls in [('baseline', baseline, base_calls), ('faithful shortcut', good, good_calls), ('condition-flipping shortcut', bad, bad_calls)]:
    pooled_tv = tv(hist[0] + hist[1], pooled)
    conditional_tv = [tv(hist[c], target[c]) for c in (0, 1)]
    accuracy = Fraction(sum(count for c in (0, 1) for x, count in hist[c].items() if parity(x) == c), 2 * SEEDS)
    assert pooled_tv == 0
    assert conditional_tv == ([1, 1] if name.startswith('condition') else [0, 0])
    print(f'{name}: denoiser calls={calls}, pooled TV={pooled_tv}, conditional TV=({conditional_tv[0]}, {conditional_tv[1]}), condition accuracy={accuracy}')
print(f'Condition-flipping shortcut: maximum conditional TV over all {len(projections)} seven-pixel projections = {max(projections)}')
print(f'Both shortcuts reduce denoiser calls by {Fraction(base_calls, bad_calls)}x; this is not a wall-clock claim.')
