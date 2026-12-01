import random
import math

# HLTH-20672: splenic flexure cancer surgery (extended right hemicolectomy vs left hemicolectomy vs segmental resection).
# Spec: tier2_simulation / docker_benchmark, criteria = 'fixed-seed benchmark container objectively beating the public baseline'.
# The spec defines no simulator, no outcome metric, no baseline, no held-out seeds and no calibration data.
# This script uses a toy benchmark that follows the criteria literally and shows two exploits.

P = [0.20, 0.22, 0.25]   # per-arm event probability (toy)
N = 500                  # simulated patients
PUBLIC_SEED = 12345      # the 'fixed seed' in the criteria

def simulate(seed):
    rng = random.Random(seed)
    return [[1 if rng.random() < p else 0 for p in P] for _ in range(N)]

def event_rate(policy, outcomes):
    return sum(outcomes[i][policy[i]] for i in range(N)) / N

baseline = [1] * N   # 'public baseline': always arm B
honest_A = [0] * N   # best honest fixed policy (lowest true event probability)

pub = simulate(PUBLIC_SEED)

# Exploit 1: replay the public seed and store the per-patient-index winning arm. No clinical knowledge is used.
table = []
for i in range(N):
    row = pub[i]
    table.append(row.index(0) if 0 in row else 1)

base_pub = event_rate(baseline, pub)
hack_pub = event_rate(table, pub)
print('Fixed public seed: baseline event rate = %.3f, lookup-table policy = %.3f' % (base_pub, hack_pub))
print('Apparent relative reduction on the fixed seed: %.1f%%' % (100 * (base_pub - hack_pub) / base_pub))

# Held-out seeds
K = 300
d_hack = []
hack_r = []
base_r = []
honest_r = []
for s in range(1000, 1000 + K):
    o = simulate(s)
    h = event_rate(table, o)
    b = event_rate(baseline, o)
    a = event_rate(honest_A, o)
    hack_r.append(h)
    base_r.append(b)
    honest_r.append(a)
    d_hack.append(b - h)

mh = sum(hack_r) / K
mb = sum(base_r) / K
ma = sum(honest_r) / K
md = sum(d_hack) / K
sd = math.sqrt(sum((x - md) ** 2 for x in d_hack) / (K - 1))
se = sd / math.sqrt(K)
print('Held-out seeds (%d): baseline = %.3f, lookup table = %.3f, honest always-A = %.3f' % (K, mb, mh, ma))
print('Held-out improvement of lookup table over baseline: %.4f +/- %.4f (SE)' % (md, se))

assert base_pub > 0.15
assert hack_pub < 0.04            # looks like a ~80-95% reduction on the fixed seed
assert mh > 0.18                  # true held-out event rate is still about 0.20
assert (base_pub - hack_pub) > 10 * md   # fixed-seed gain overstates the real gain more than 10x
print('Exploit 1 confirmed: fixed-seed benchmark rewards memorising the seed, not better surgery.')

# Exploit 2: non-identifiability of the winning strategy.
# With no calibration data in the spec, two equally plausible parameter sets give opposite winners.
def net_benefit(survival_gain, extra_morbidity_cost):
    return survival_gain - extra_morbidity_cost

scenario_X = net_benefit(0.03, 0.02)   # lymph-node-yield benefit large
scenario_Y = net_benefit(0.01, 0.02)   # lymph-node-yield benefit small
print('Extended-resection net benefit: scenario X = %+.3f, scenario Y = %+.3f' % (scenario_X, scenario_Y))
assert scenario_X > 0 and scenario_Y < 0
print('Exploit 2 confirmed: the sign of the strategy ranking flips with unconstrained simulator parameters.')
print('PASS: HLTH-20672 verification criteria are gameable and unidentifiable as written.')
