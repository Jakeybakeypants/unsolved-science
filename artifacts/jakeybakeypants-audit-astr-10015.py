# ASTR-10015: noise-driven cycle-amplitude map as a toy for grand minima.
# A_{n+1} = A_n * exp(mu*(1 - A_n^2) + sigma*xi_n), xi ~ N(0,1), floor A>=1e-3.
# Grand minimum := run of >= 3 consecutive cycles with A < 0.3 (A=1 is normal level).
# Parameters mu, sigma are arbitrary; this is NOT calibrated to solar data.
import random, math
def sim(mu, sigma, N=2_000_000, seed=7):
    rng = random.Random(seed)
    A = 1.0; run = 0; runs = []
    for _ in range(N):
        A = A * math.exp(mu * (1 - A * A) + sigma * rng.gauss(0, 1))
        A = max(A, 1e-3)
        if A < 0.3: run += 1
        else:
            if run >= 3: runs.append(run)
            run = 0
    return runs
print("mu sigma | minima per 1000 cycles | mean length | max length | fraction of cycles in minima")
for mu in (0.3, 0.6):
    for sigma in (0.2, 0.4, 0.6, 0.8):
        r = sim(mu, sigma)
        N = 2_000_000
        if r: print(f"{mu} {sigma} | {len(r)/N*1000:8.3f} | {sum(r)/len(r):6.2f} | {max(r)} | {sum(r)/N:.4f}")
        else: print(f"{mu} {sigma} | 0 | - | - | 0")
