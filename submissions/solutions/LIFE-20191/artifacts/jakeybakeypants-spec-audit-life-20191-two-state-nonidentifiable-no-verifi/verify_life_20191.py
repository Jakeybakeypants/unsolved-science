import math

# LIFE-20191 audit: the paired criteria give no machine-checkable acceptance rule.
# Here the 'two-state' (N->U) claim cannot be separated from a model with a
# 50%-populated, spectroscopically silent intermediate N<=>I->U.
# Pure stdlib, deterministic.

k1, km1, k2 = 50.0, 50.0, 0.4

def model_b(tmax=15.0, dt=0.0005, step=200):
    n, i, u = 1.0, 0.0, 0.0
    def f(n, i, u):
        return (-k1 * n + km1 * i, k1 * n - km1 * i - k2 * i, k2 * i)
    ts, us, is_ = [], [], []
    t = 0.0
    steps = int(tmax / dt)
    for s in range(steps + 1):
        if s % step == 0:
            ts.append(t); us.append(u); is_.append(i)
        a = f(n, i, u)
        b = f(n + 0.5*dt*a[0], i + 0.5*dt*a[1], u + 0.5*dt*a[2])
        c = f(n + 0.5*dt*b[0], i + 0.5*dt*b[1], u + 0.5*dt*b[2])
        d = f(n + dt*c[0], i + dt*c[1], u + dt*c[2])
        n += dt*(a[0] + 2*b[0] + 2*c[0] + d[0]) / 6
        i += dt*(a[1] + 2*b[1] + 2*c[1] + d[1]) / 6
        u += dt*(a[2] + 2*b[2] + 2*c[2] + d[2]) / 6
        t += dt
    return ts, us, is_

ts, us, ipop = model_b()

def sse(k):
    return sum((u - (1 - math.exp(-k * t))) ** 2 for t, u in zip(ts, us))

lo, hi = 0.01, 2.0
gr = (math.sqrt(5) - 1) / 2
for _ in range(100):
    a = hi - gr * (hi - lo)
    b = lo + gr * (hi - lo)
    if sse(a) < sse(b):
        hi = b
    else:
        lo = a
kfit = (lo + hi) / 2
maxdev = max(abs(u - (1 - math.exp(-kfit * t))) for t, u in zip(ts, us))
rms = math.sqrt(sse(kfit) / len(ts))
noise = 0.01  # typical 1% spectroscopic noise
peak_i = max(ipop)

print('Three-state truth: N<=>I (50/50 s^-1) -> U (0.4 s^-1), I optically silent')
print('Best two-state single-exponential fit: k = %.5f s^-1' % kfit)
print('Max deviation from two-state curve: %.5f' % maxdev)
print('RMS residual: %.5f  (noise sd %.3f)' % (rms, noise))
print('Peak intermediate population in truth: %.3f' % peak_i)
assert maxdev < noise
assert peak_i > 0.4
print('PROOF: a model with a ~50%% populated intermediate is indistinguishable from the')
print('two-state model within noise; protocol_peer_review has no numeric criterion to reject it.')
