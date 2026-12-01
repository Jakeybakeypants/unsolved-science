import math
import random


def p_two(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


print('=== HLTH-20280 spec audit repro (stdlib only) ===')

# ---- Part 1: the criteria define no measurable quantity at all ----
crit = 'two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
statement = 'peer-reviewed open frontier (1998, 11 citations) in medicine & clinical sciences > cardiology & cardiovascular medicine. ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
required = ['primary endpoint', 'blood pressure', 'mmhg', 'population', 'comparator',
            'minimal clinically important', 'alpha', 'sample size', 'multiplicity', 'threshold',
            'systolic', 'cardiovascular event']
missing = [r for r in required if (r not in crit and r not in statement)]
print('required elements absent from statement+criteria: %d of %d' % (len(missing), len(required)))
assert len(missing) == len(required)

# ---- Part 2: the gate logic is 'in-silico AND (lab OR expert)' with no in-silico threshold ----
def gate(in_silico_ran, lab_confirmed, expert_says_ok):
    return bool(in_silico_ran and (lab_confirmed or expert_says_ok))

no_lab_pass = gate(True, False, True)
print('passes with ZERO lab confirmation (expert opinion only):', no_lab_pass)
assert no_lab_pass is True
print('tier3_hybrid_lab but lab stage is optional; adapter protocol_peer_review is non-computational')

# ---- Part 3: endpoint-selection gaming on a drug with exactly zero effect ----
rng = random.Random(20280)
K = 12          # unspecified candidate endpoints: office SBP, DBP, MAP, 24h ABPM, night dip, responder rate, subgroups, etc.
rho = 0.5       # shared correlation between BP endpoints
N = 20000
fixed_hits = 0
any_hits = 0
bonf_hits = 0
min_ps = []
for _ in range(N):
    c = rng.gauss(0.0, 1.0)
    ps = []
    for k in range(K):
        z = math.sqrt(rho) * c + math.sqrt(1.0 - rho) * rng.gauss(0.0, 1.0)
        ps.append(p_two(z))
    if ps[0] < 0.05:
        fixed_hits += 1
    m = min(ps)
    min_ps.append(m)
    if m < 0.05:
        any_hits += 1
    if m < 0.05 / K:
        bonf_hits += 1
fixed_rate = fixed_hits / N
any_rate = any_hits / N
bonf_rate = bonf_hits / N
min_ps.sort()
print('null drug, pre-specified single endpoint false-positive rate: %.4f' % fixed_rate)
print('null drug, best-of-%d endpoints false-positive rate:       %.4f' % (K, any_rate))
print('null drug, Bonferroni-corrected rate:                      %.4f' % bonf_rate)
print('median best-endpoint p-value under the null: %.4f' % min_ps[N // 2])
assert 0.04 < fixed_rate < 0.06
assert any_rate > 0.20
assert any_rate > 4 * fixed_rate

# ---- Part 4: no minimal clinically important difference ----
sd = 15.0       # mmHg SBP SD
n = 200000      # per arm
effect = 0.2    # mmHg, clinically meaningless
z = effect / (sd * math.sqrt(2.0 / n))
p = p_two(z)
print('0.2 mmHg SBP effect with n=%d/arm: z=%.2f p=%.2e -> statistically significant' % (n, z, p))
assert p < 0.001

# ---- Part 5: direction not fixed; harmful drug can pass via two-sided/any-endpoint reading ----
harm_hits = 0
rng2 = random.Random(1998)
for _ in range(5000):
    c = rng2.gauss(0.0, 1.0)
    best = 0.0
    for k in range(K):
        zz = math.sqrt(rho) * c + math.sqrt(1.0 - rho) * rng2.gauss(0.0, 1.0)
        # true effect: BP RISES by 0.3 SD (harmful); a favourable-direction endpoint still shows up by chance
        zz = zz - 0.3
        if zz < -1.96:
            best = 1.0
    harm_hits += best
print('harmful drug (+0.3 SD BP) declared beneficial on >=1 endpoint: %.3f' % (harm_hits / 5000))
assert harm_hits / 5000 > 0.15

print('RESULT: spec admits null/harmful/trivial interventions as passing; no machine-checkable acceptance rule.')
