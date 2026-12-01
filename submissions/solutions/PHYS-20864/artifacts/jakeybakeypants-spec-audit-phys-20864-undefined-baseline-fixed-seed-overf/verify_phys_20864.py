import math
import random

# Pure stdlib (no numpy) so it runs in any Python 3 environment.
q = 1.602176634e-19
k = 1.380649e-23
eps = 11.7 * 8.8541878128e-12


def seto_barrier_J(L, N):
    # depletion-limited regime (L*Nt > N): Eb = q^2 L^2 N / (8 eps)
    return q * q * L * L * N / (8.0 * eps)


def ln_mu(T, L, N, mu0=1.0e-3):
    return math.log(mu0) - seto_barrier_J(L, N) / (k * T)


# ---------- Part 1: identifiability ----------
Ts = [200.0 + 10.0 * i for i in range(21)]
L1, N1 = 50e-9, 1.0e23
L2, N2 = 100e-9, 0.25e23  # L^2 * N identical
max_diff = max(abs(ln_mu(T, L1, N1) - ln_mu(T, L2, N2)) for T in Ts)
print('Part 1: Eb(L=50nm,N=1e17cm-3) = %.4f eV' % (seto_barrier_J(L1, N1) / q))
print('Part 1: Eb(L=100nm,N=2.5e16cm-3) = %.4f eV' % (seto_barrier_J(L2, N2) / q))
print('Part 1: max |delta ln mu| between two different grain sizes = %.3e' % max_diff)
assert max_diff < 1e-9
print('  -> grain size and doping are NOT separately identifiable from transport data.')

# ---------- Part 2: fixed-seed benchmark gaming ----------
sigma = 0.05
truth = [ln_mu(T, L1, N1) for T in Ts]


def make_data(seed):
    r = random.Random(seed)
    return [t + r.gauss(0.0, sigma) for t in truth]


def ols_fit(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    return my - b * mx, b


def rmse(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


FIXED_SEED = 12345
fixed = make_data(FIXED_SEED)

# Baseline A: constant model (weak 'public baseline')
meanv = sum(fixed) / len(fixed)
# Baseline B: Arrhenius/Seto fit in 1/T (physically sensible baseline)
a, b = ols_fit([1.0 / T for T in Ts], fixed)

# Cheat: lookup table memorising the fixed-seed benchmark realisation, no physics
memo = {T: y for T, y in zip(Ts, fixed)}


def pred_const(T):
    return meanv


def pred_arr(T):
    return a + b / T


def pred_cheat(T):
    return memo[T]


def score_vs(pred, data):
    return rmse([pred(T) for T in Ts], data)


print('\nPart 2: benchmark on the FIXED seed (what a fixed-seed container checks)')
for name, p in (('constant baseline', pred_const), ('Arrhenius baseline', pred_arr), ('memorised lookup cheat', pred_cheat)):
    print('  %-24s RMSE(ln mu) = %.5f' % (name, score_vs(p, fixed)))
assert score_vs(pred_cheat, fixed) < 1e-12
assert score_vs(pred_cheat, fixed) < score_vs(pred_arr, fixed)
print('  -> zero-physics cheat objectively beats BOTH baselines on the fixed seed.')

fresh = [make_data(s) for s in range(1000, 1200)]


def mean_fresh(p):
    return sum(score_vs(p, d) for d in fresh) / len(fresh)


c_f, a_f, k_f = mean_fresh(pred_const), mean_fresh(pred_arr), mean_fresh(pred_cheat)
print('\nPart 2: same predictors on 200 fresh seeds')
print('  constant baseline        mean RMSE = %.5f' % c_f)
print('  Arrhenius baseline       mean RMSE = %.5f' % a_f)
print('  memorised lookup cheat   mean RMSE = %.5f' % k_f)
assert k_f > a_f

print('\nRMSE against the noiseless truth (generalisation):')
print('  Arrhenius = %.5f, cheat = %.5f' % (score_vs(pred_arr, truth), score_vs(pred_cheat, truth)))
assert score_vs(pred_arr, truth) < score_vs(pred_cheat, truth)

# Baseline ambiguity: a wrong-physics model (linear in T) flips the verdict by baseline choice
al, bl = ols_fit(Ts, fixed)


def pred_wrong(T):
    return al + bl * T


w = score_vs(pred_wrong, fixed)
print('\nBaseline ambiguity: linear-in-T model RMSE=%.5f vs constant=%.5f vs Arrhenius=%.5f' % (w, score_vs(pred_const, fixed), score_vs(pred_arr, fixed)))
assert w < score_vs(pred_const, fixed)
assert w > score_vs(pred_arr, fixed)
print('  -> it beats the constant baseline but not the Arrhenius one: pass/fail depends on the unspecified baseline.')
print('\nCONCLUSION: no metric, baseline, dataset or seed policy is defined; the fixed-seed criterion is gameable by memorisation and the physics is underdetermined.')
