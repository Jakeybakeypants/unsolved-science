import math
import random

# PHYS-20123: Armstrong-Frederick (AF) kinematic hardening model.
# 1D rate-independent plasticity, dalpha = C*dep - G*alpha*|dep|.
# Spec: tier2_simulation / docker_benchmark, 'fixed-seed benchmark container
# objectively beating the public baseline'. No baseline, metric, observable,
# load-history distribution or held-out seeds are defined.
# This script uses only the Python standard library.

E, SY, C, G = 200000.0, 200.0, 60000.0, 300.0


def make_history(seed, nseg=8):
    rng = random.Random(seed)
    hist = []
    for k in range(nseg):
        amp = rng.uniform(0.0015, 0.006)
        hist.append(amp if k % 2 == 0 else -amp)
    return hist


def simulate(history, n, mode):
    eps = sig = alpha = ep = 0.0
    out = []
    for tgt in history:
        de = (tgt - eps) / n
        for _ in range(n):
            eps += de
            st = sig + E * de
            f = abs(st - alpha) - SY
            if f > 0:
                s = 1.0 if st - alpha > 0 else -1.0
                if mode == 'exact':
                    def a_of(dp):
                        return s * C / G + (alpha - s * C / G) * math.exp(-G * dp)
                    lo, hi = 0.0, f / E
                    for _i in range(50):
                        mid = 0.5 * (lo + hi)
                        gval = s * (st - E * s * mid - a_of(mid)) - SY
                        if gval > 0:
                            lo = mid
                        else:
                            hi = mid
                    dp = 0.5 * (lo + hi)
                    alpha = a_of(dp)
                else:  # explicit Euler on the backstress
                    dp = f / E
                    alpha = alpha + s * C * dp - G * alpha * dp
                sig = st - E * s * dp
                ep += s * dp
            else:
                sig = st
        out.append(ep)  # observable: plastic strain at end of each segment
    return out


def rmse(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


FIXED_SEED = 12345
HELD_OUT = [1, 2, 3, 4, 5]
REF_N = 200

ref_fixed = simulate(make_history(FIXED_SEED), REF_N, 'exact')

# ---- Exploit 1: fixed-seed memoriser ----
# It never simulates anything; it returns the stored answer for the fixed seed.
def memoriser(history):
    return list(ref_fixed)

base_n = 20
base_fixed = rmse(simulate(make_history(FIXED_SEED), base_n, 'euler'), ref_fixed)
mem_fixed = rmse(memoriser(make_history(FIXED_SEED)), ref_fixed)

base_held = []
mem_held = []
for sd in HELD_OUT:
    h = make_history(sd)
    r = simulate(h, REF_N, 'exact')
    base_held.append(rmse(simulate(h, base_n, 'euler'), r))
    mem_held.append(rmse(memoriser(h), r))
base_held_m = sum(base_held) / len(base_held)
mem_held_m = sum(mem_held) / len(mem_held)

print('Exploit 1: fixed-seed memoriser (no physics at all)')
print('  fixed seed  RMSE(plastic strain): baseline Euler n=%d = %.3e, memoriser = %.3e'
      % (base_n, base_fixed, mem_fixed))
print('  held-out    mean RMSE: baseline = %.3e, memoriser = %.3e (%.0fx worse)'
      % (base_held_m, mem_held_m, mem_held_m / base_held_m))
assert mem_fixed == 0.0 and mem_fixed < base_fixed
assert mem_held_m > 5 * base_held_m

# ---- Exploit 2: 'public baseline' is not identified ----
# Same candidate (Euler n=60, same code, same seed), three plausible baselines.
cand = rmse(simulate(make_history(FIXED_SEED), 60, 'euler'), ref_fixed)
print('Exploit 2: baseline ambiguity (candidate = Euler n=60, RMSE %.3e)' % cand)
verdicts = {}
for bn in (5, 20, 400):
    b = rmse(simulate(make_history(FIXED_SEED), bn, 'euler'), ref_fixed)
    verdicts[bn] = cand < b
    print('  baseline Euler n=%3d RMSE %.3e -> candidate beats baseline: %s'
          % (bn, b, verdicts[bn]))
assert verdicts[5] and verdicts[20] and not verdicts[400]

# ---- Exploit 3: reference itself is not specified ----
# The reference for 'objectively beating' is unspecified. Two internally
# consistent exact return-map references differ in resolution, so the ranking
# threshold depends on this hidden choice.
ref_alt = simulate(make_history(FIXED_SEED), 50, 'exact')
print('Exploit 3: exact-return-map references n=50 vs n=%d differ by RMSE %.3e'
      % (REF_N, rmse(ref_alt, ref_fixed)))

# ---- Observable: model bound that a simulation score does not test ----
# AF backstress is bounded by C/G; the linear Prager limit (G=0) is not.
p = 0.05
print('Invariant: AF |alpha| <= C/G = %.1f; Prager alpha at p=%.2f = %.1f'
      % (C / G, p, C * p))

print('CONCLUSION: the benchmark criteria admit a seed-memorising non-solution, '
      'an arbitrary baseline choice flips pass/fail, and none of this addresses '
      'the paper\'s mathematical open problems (existence, uniqueness, stability).')
