import math
from statistics import NormalDist

spec = {
    'id': 'HLTH-20310',
    'title': 'The remaining unsolved problems for rational antibiotic therapy use in pediatric community-acquired pneumonia',
    'statement': 'Peer-reviewed open frontier (2022, 5 citations) in Medicine & Clinical Sciences > Pulmonary & Critical Care. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/hlth-20310',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}


def tokens(text):
    out = []
    cur = ''
    for ch in text.lower():
        if ch.isalnum():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return set(out)


print('=== PART 1: statement + criteria contain no checkable task ===')
text_tokens = tokens(spec['statement']) | tokens(spec['verification']['criteria'])
required = {
    'endpoint': {'cure', 'failure', 'endpoint', 'mortality', 'relapse', 'outcome'},
    'population': {'children', 'infants', 'age', 'years', 'months'},
    'comparator/regimen': {'amoxicillin', 'placebo', 'days', 'duration', 'dose', 'regimen'},
    'noninferiority margin / threshold': {'margin', 'noninferiority', 'threshold', 'delta'},
    'sample size / power': {'power', 'alpha', 'sample'},
}
missing = 0
for name, words in required.items():
    found = sorted(words & text_tokens)
    print(f'  {name:36s} found={found}')
    if not found:
        missing += 1
print(f'  -> {missing}/{len(required)} required elements absent')
assert missing == len(required)

v = spec['verification']
print('  tier =', v['tier'], '| adapter =', v['adapter'], '| repo =', v['verifier_repo'])
print('  repo is pending (no executable verifier):', 'pending' in v['verifier_repo'])
print('  compute_runs_on =', v['compute_runs_on'], '(self-reported, no independent execution)')
lab_tokens = {'lab', 'experimental', 'in', 'silico'}
print('  criteria demand lab confirmation:', 'lab' in tokens(v['criteria']),
      '| title mentions a bench-testable system:', bool({'cells', 'assay', 'protein', 'strain'} & tokens(spec['title'])))

print()
print('=== PART 2: unspecified margin flips pass/fail on identical data ===')
z = NormalDist().inv_cdf(0.975)
n = 300
f_short, f_long = 24, 18
p1, p2 = f_short / n, f_long / n
diff = p1 - p2
se = math.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n)
upper = diff + z * se
print(f'  short-course failure {p1:.3f}, long-course failure {p2:.3f}, diff {diff:.3f}, upper 97.5% bound {upper:.4f}')
verdicts = {}
for margin in (0.04, 0.05, 0.075, 0.10):
    verdicts[margin] = upper < margin
    print(f'  margin {margin:.3f}: non-inferior = {verdicts[margin]}')
assert verdicts[0.10] and verdicts[0.075] and not verdicts[0.05] and not verdicts[0.04]
print('  -> same dataset is a valid or invalid solution depending on an unspecified margin')

print()
print('=== PART 3: required sample size is unidentified ===')
sizes = []
for p in (0.03, 0.05, 0.10, 0.15):
    for delta in (0.03, 0.05, 0.10):
        for power in (0.80, 0.90):
            za = NormalDist().inv_cdf(0.975)
            zb = NormalDist().inv_cdf(power)
            n_arm = math.ceil((za + zb) ** 2 * 2 * p * (1 - p) / delta ** 2)
            sizes.append(n_arm)
lo, hi = min(sizes), max(sizes)
print(f'  per-arm n across plausible choices: min={lo}, max={hi}, ratio={hi / lo:.1f}x')
assert hi / lo > 30

print()
print('RESULT: no endpoint, population, regimen, margin or power is fixed; the lab stage does not')
print('apply to a clinical-trial question; the verifier is pending. Outcome is reviewer discretion.')
