import math

# Pure-stdlib demo (no numpy/scipy needed).
# Minimal hemostasis-style thrombin model: prothrombin P -> thrombin T, with inhibition h.
#   P' = -k*E*P ;  T' = k*E*P - h*T
# E = enzyme (factor Xa-like) amount, k = catalytic rate. Only the product a = k*E enters the dynamics.

def rk4(E, k, h=0.3, tmax=40.0, dt=0.01):
    a = k * E
    def f(P, T):
        return (-a * P, a * P - h * T)
    P, T = 1.0, 0.0
    out = [T]
    n = int(round(tmax / dt))
    for _ in range(n):
        k1 = f(P, T)
        k2 = f(P + 0.5 * dt * k1[0], T + 0.5 * dt * k1[1])
        k3 = f(P + 0.5 * dt * k2[0], T + 0.5 * dt * k2[1])
        k4 = f(P + dt * k3[0], T + dt * k3[1])
        P += dt * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]) / 6.0
        T += dt * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]) / 6.0
        out.append(T)
    return out

def metrics(curve, dt=0.01):
    peak = max(curve)
    tpeak = curve.index(peak) * dt
    etp = sum((curve[i] + curve[i + 1]) * 0.5 * dt for i in range(len(curve) - 1))
    return peak, tpeak, etp

# --- Part 1: two very different mechanistic parameter sets, identical observables ---
A = (1.0, 2.0)    # E=1,   k=2
B = (8.0, 0.25)   # E=8,   k=0.25  (8x enzyme, 1/8 catalytic rate)
C = (0.05, 40.0)  # E=0.05,k=40    (20x less enzyme, 20x faster)
cA, cB, cC = rk4(*A), rk4(*B), rk4(*C)
maxdiff_AB = max(abs(x - y) for x, y in zip(cA, cB))
maxdiff_AC = max(abs(x - y) for x, y in zip(cA, cC))
print('Thrombin-generation curve, set A (E=1,k=2) vs B (E=8,k=0.25): max |dT| =', maxdiff_AB)
print('Thrombin-generation curve, set A (E=1,k=2) vs C (E=0.05,k=40): max |dT| =', maxdiff_AC)
mA, mB, mC = metrics(cA), metrics(cB), metrics(cC)
print('peak/tpeak/ETP  A:', mA)
print('peak/tpeak/ETP  B:', mB)
print('peak/tpeak/ETP  C:', mC)
assert maxdiff_AB < 1e-9 and maxdiff_AC < 1e-9

# --- Part 2: 'in-silico screening' over (E,k) cannot select a unique mechanism ---
def analytic(a, h, ts):
    if abs(a - h) < 1e-9:
        a += 1e-6
    return [a / (h - a) * (math.exp(-a * t) - math.exp(-h * t)) for t in ts]

h = 0.3
ts = [0.2 * i for i in range(201)]
data = analytic(2.0, h, ts)  # noise-free 'ground truth' generated with E*k = 2
peak = max(data)
N = 30
grid = [10 ** (-1 + 2 * i / (N - 1)) for i in range(N)]  # 0.1 .. 10 log-spaced
accepted = []
for E in grid:
    for k in grid:
        pred = analytic(k * E, h, ts)
        rmse = math.sqrt(sum((p - d) ** 2 for p, d in zip(pred, data)) / len(ts))
        if rmse < 0.01 * peak:
            accepted.append((E, k))
Es = [e for e, _ in accepted]
ks = [k for _, k in accepted]
print('Grid points fitting data within 1%% of peak: %d of %d' % (len(accepted), N * N))
print('Accepted E range: %.3f - %.3f (ratio %.1fx)' % (min(Es), max(Es), max(Es) / min(Es)))
print('Accepted k range: %.3f - %.3f (ratio %.1fx)' % (min(ks), max(ks), max(ks) / min(ks)))
assert len(accepted) >= 5 and max(Es) / min(Es) > 10

# --- Part 3: the verification criteria text contains no testable constraint ---
criteria = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
has_digit = any(ch.isdigit() for ch in criteria)
print('Criteria contains any numeric threshold/tolerance? ', has_digit)
print('Criteria allows "or expert review" to replace lab confirmation? ', 'or expert review' in criteria)
print('Criteria names an observable, dataset, model, or metric? ', any(w in criteria.lower() for w in ('thrombin', 'inr', 'aptt', 'dataset', 'rmse', 'auc')))
assert not has_digit
print('RESULT: mechanistic parameters are unidentifiable from the usual observables, and the criteria fix no observable, tolerance, or pass rule -> gameable spec.')
