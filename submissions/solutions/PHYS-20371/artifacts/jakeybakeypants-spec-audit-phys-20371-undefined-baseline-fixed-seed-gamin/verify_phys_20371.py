import math
import random

# PHYS-20371 spec audit: the criteria say 'Reproducible simulation or fixed-seed
# benchmark container objectively beating the public baseline'.
# The spec names no observable, no error metric, no baseline, no seed policy and
# no precision target, although the source paper is about high-precision CEM.
# Stand-in CEM kernel: the periodic-Green's-function lattice sum
#   S(x) = sum_{n>=1} cos(n x)/n = -ln(2 sin(x/2)),  0 < x < 2 pi,
# which converges slowly. Truncated double-precision sums are the 'baseline'.
# Stdlib only, no numpy.


def truth(x):
    return -math.log(2.0 * math.sin(x / 2.0))


def instances(seed, n=20):
    r = random.Random(seed)
    return [r.uniform(0.1, 2.0 * math.pi - 0.1) for _ in range(n)]


def trunc_sum(x, N):
    s = 0.0
    for k in range(1, N + 1):
        s += math.cos(k * x) / k
    return s


def max_err(solver, xs):
    return max(abs(solver(x) - truth(x)) for x in xs)


FIXED_SEED = 12345
xs_fixed = instances(FIXED_SEED)

# 1. Public baseline: truncated sum with N=200 terms.
baseline = lambda x: trunc_sum(x, 200)

# 2. Cheater: no physics. Since the seed is fixed and the container runs on
# contributor_local, it just memorises the benchmark answers in a table.
table = {round(x, 12): truth(x) for x in xs_fixed}


def cheater(x):
    return table.get(round(x, 12), 0.0)  # constant fallback for unseen inputs


e_base = max_err(baseline, xs_fixed)
e_cheat = max_err(cheater, xs_fixed)
print('Fixed seed %d: baseline(N=200) max err = %.3e' % (FIXED_SEED, e_base))
print('Fixed seed %d: memorising cheater max err = %.3e' % (FIXED_SEED, e_cheat))
print('Cheater objectively beats baseline on the fixed-seed benchmark:', e_cheat < e_base)
assert e_cheat < e_base
assert e_cheat == 0.0

# 3. Fresh seeds: the cheater contains no method and fails badly.
fresh_cheat = []
fresh_base = []
for s in range(1, 6):
    xs = instances(s)
    fresh_cheat.append(max_err(cheater, xs))
    fresh_base.append(max_err(baseline, xs))
print('Fresh seeds 1-5: cheater max errs   =', ['%.2e' % v for v in fresh_cheat])
print('Fresh seeds 1-5: baseline max errs  =', ['%.2e' % v for v in fresh_base])
assert all(c > 5.0 * b for c, b in zip(fresh_cheat, fresh_base))
print('On held-out seeds the cheater is worse than the baseline by factors',
      ['%.0f' % (c / b) for c, b in zip(fresh_cheat, fresh_base)])

# 4. 'The public baseline' is undefined: the same honest solver (N=2000)
# wins or loses depending on which baseline truncation is picked.
honest = lambda x: trunc_sum(x, 2000)
e_h = max_err(honest, xs_fixed)
for N in (200, 20000):
    e_b = max_err(lambda x, N=N: trunc_sum(x, N), xs_fixed)
    print('Honest N=2000 err %.2e vs baseline N=%d err %.2e -> beats baseline: %s'
          % (e_h, N, e_b, e_h < e_b))

# 5. Metric ambiguity: max-abs error and RMS error can rank solvers differently
# because the criteria do not name the metric. Print both for the two sums.


def rms(solver, xs):
    return math.sqrt(sum((solver(x) - truth(x)) ** 2 for x in xs) / len(xs))


print('baseline  max=%.3e rms=%.3e' % (e_base, rms(baseline, xs_fixed)))
print('honest    max=%.3e rms=%.3e' % (e_h, rms(honest, xs_fixed)))
print('PROOF: fixed-seed, metric-free, baseline-free criteria are gameable by a lookup table with zero error.')
