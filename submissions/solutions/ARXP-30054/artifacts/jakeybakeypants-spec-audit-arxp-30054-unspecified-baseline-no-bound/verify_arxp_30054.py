import math
import random

# Stdlib-only reproduction (no numpy needed).

# ---- 1. Catalog statement is truncated and names no concrete problem ----
stmt = ('With the recent advancements and developments in quantum technologies, the emerging field of quantum communication and networking has gained the attention of the researchers. Owing to the unique properties of quantum mechanics, viz., quantum superposition and entanglement, this new area of quantum communication has shown potential to replace modernday...')
print('[1] statement length:', len(stmt), '| ends with ellipsis:', stmt.endswith('...'))
print('[1] last word cut mid-phrase:', repr(stmt.split()[-1]))
for kw in ('baseline', 'key rate', 'QBER', 'metric', 'seed', 'distance', 'loss', 'secret key'):
    print('    keyword %-11s present in statement: %s' % (kw, kw.lower() in stmt.lower()))

criteria = 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
print('[1] criteria text:', criteria)
print('    -> no baseline, metric, channel model, threat model, or margin is defined.')

# ---- 2. Missing physical constraint: no secret-key capacity (PLOB) bound ----
# Naive 'simulation' reporting the sifted-key rate of a weak-coherent source
# (mean photon number mu=5, pure-loss channel eta=1e-3), no privacy amplification.
rng = random.Random(12345)
eta, mu, n = 1e-3, 5.0, 400_000
p_det = 1 - math.exp(-mu * eta)
det = sum(1 for _ in range(n) if rng.random() < p_det)
sifted_rate = 0.5 * det / n  # BB84 basis sifting only
analytic = 0.5 * p_det
plob = -math.log2(1 - eta)  # PLOB repeaterless secret-key capacity, bits/channel use
print('\n[2] pure-loss channel eta=%g, mu=%g' % (eta, mu))
print('    naive simulated key rate (bits/pulse): %.6f (analytic %.6f)' % (sifted_rate, analytic))
print('    PLOB secret-key capacity (bits/use):   %.6f' % plob)
print('    ratio naive/PLOB: %.2fx  -> exceeds the fundamental bound: %s' % (sifted_rate / plob, sifted_rate > plob))
print('    (multi-photon pulses are fully PNS-attackable, so this rate is insecure, yet a')
print('     spec that only says beat the baseline cannot reject it)')

# ---- 3. Fixed-seed benchmark gaming: identical protocol, pick the best seed ----
def run(seed, n=5000, eta=0.01):
    r = random.Random(seed)
    return 0.5 * sum(1 for _ in range(n) if r.random() < eta) / n

baseline = run(0)
cands = [run(s) for s in range(1, 1001)]
best = max(cands)
beat = sum(1 for c in cands if c > baseline) / len(cands)
beat5 = sum(1 for c in cands if c >= 1.05 * baseline) / len(cands)
print('\n[3] identical protocol, only the RNG seed differs')
print('    baseline (seed 0) rate: %.6f' % baseline)
print('    best of 1000 seeds:     %.6f  (+%.1f%% over baseline)' % (best, 100 * (best / baseline - 1)))
print('    fraction of seeds that beat baseline: %.1f%%' % (100 * beat))
print('    fraction beating by >=5%%: %.1f%%' % (100 * beat5))
print('    -> zero algorithmic improvement is reported as objectively beating the baseline.')
assert sifted_rate > plob and best > baseline
print('\nLOOPHOLE CONFIRMED')
