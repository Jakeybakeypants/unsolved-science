import math


def run(M, k, mu, lam, T, dt=0.01):
    # Markov chain on total remaining Erlang phases m (0..M).
    # Arrival at rate lam(t) adds k phases (blocked if m+k > M, i.e. truncation).
    # Each phase completes at rate k*mu.
    p = [0.0] * (M + 1)
    p[0] = 1.0

    def f(t, p):
        l = lam(t)
        d = [0.0] * (M + 1)
        for m in range(M + 1):
            x = p[m]
            out = 0.0
            if m + k <= M:
                d[m + k] += l * x
                out += l
            if m > 0:
                d[m - 1] += k * mu * x
                out += k * mu
            d[m] -= out * x
        return d

    n = int(round(T / dt))
    t = 0.0
    for _ in range(n):
        k1 = f(t, p)
        k2 = f(t + dt / 2, [a + dt / 2 * b for a, b in zip(p, k1)])
        k3 = f(t + dt / 2, [a + dt / 2 * b for a, b in zip(p, k2)])
        k4 = f(t + dt, [a + dt * b for a, b in zip(p, k3)])
        p = [a + dt / 6 * (b + 2 * c + 2 * d_ + e) for a, b, c, d_, e in zip(p, k1, k2, k3, k4)]
        t += dt
    EN = sum((-(-m // k)) * p[m] for m in range(M + 1))   # E[customers in system]
    EPh = sum(m * p[m] for m in range(M + 1)) / k          # E[phases]/k
    return EN, EPh, sum(p)


k, mu = 2, 1.0

print('=== Test 1: truncation makes zero-approximation verification unattainable ===')
over = lambda t: 3.0
res = {}
for M in (20, 60, 200):
    EN, EPh, mass = run(M, k, mu, over, 5.0)
    res[M] = EN
    print('M=%3d  E[N(5)]=%.6f  mass=%.9f' % (M, EN, mass))
gapA = abs(res[200] - res[20])
print('gap between truncation levels 20 and 200: %.4f' % gapA)

print('=== Test 2: two natural readings of the state variable disagree ===')
EN, EPh, _ = run(100, k, mu, over, 5.0)
gapB = abs(EN - EPh)
print('E[customers N]=%.6f  E[phases/k]=%.6f  gap=%.4f' % (EN, EPh, gapB))

print('=== Test 3: lambda(t) is not specified; equal-period-mean rates give different answers ===')
const = lambda t: 0.8
sinus = lambda t: 0.8 * (1 + 0.9 * math.sin(2 * math.pi * t / 10.0))
ENc, _, _ = run(60, k, mu, const, 2.5)
ENs, _, _ = run(60, k, mu, sinus, 2.5)
gapC = abs(ENc - ENs)
print('E[N(2.5)] constant=%.6f sinusoidal=%.6f gap=%.4f' % (ENc, ENs, gapC))

ok = gapA > 0.5 and gapB > 0.1 and gapC > 0.2
print('Result: tier1_formal / exact_numeric_verifier with zero approximation cannot be met; no state variable, lambda(t), k, mu, or initial condition is fixed.')
print('EXPLOIT_DEMONSTRATED' if ok else 'NOT_DEMONSTRATED')
