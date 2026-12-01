import math

SPEC = {
    'title': 'Hyperlipidemia in children: Unsolved problems',
    'statement': 'Peer-reviewed open frontier (2023, 0 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20398',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
    'bounty_usd': 0,
}


def has_digit(s):
    return any(c.isdigit() for c in s)


print('=== Part 1: static content audit of the spec ===')
text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
clinical_terms = ['ldl', 'cholesterol', 'triglycer', 'child', 'pediatric', 'hyperlipid', 'mg/dl', 'mmol', 'familial', 'statin']
hits = [t for t in clinical_terms if t in text]
print('clinical terms found in statement+criteria:', hits)
print('numeric threshold/endpoint in criteria:', has_digit(SPEC['criteria']))
print('verifier is pending (no executable verifier):', 'pending' in SPEC['verifier_repo'])
print('tier needs lab stage but compute_runs_on =', SPEC['compute_runs_on'], 'and bounty =', SPEC['bounty_usd'])
assert hits == []
assert not has_digit(SPEC['criteria'])

print()
print('=== Part 2: the only machine-checkable reading of the criteria accepts everything ===')


def accepts(sub):
    # Best-effort formalization of 'in-silico screening then lab/expert review'.
    # The spec gives no target quantity, cohort, threshold, or comparator,
    # so the only checkable content is non-emptiness of each stage.
    return bool(sub.get('in_silico')) and bool(sub.get('expert_review'))


subs = {
    'trivial arithmetic': {'in_silico': 'print(1+1)', 'expert_review': 'looks fine'},
    'claim LDL cutoff 130 mg/dL': {'in_silico': 'cutoff=130', 'expert_review': 'approved'},
    'contradictory claim LDL cutoff 160 mg/dL': {'in_silico': 'cutoff=160', 'expert_review': 'approved'},
    'claim adults not children': {'in_silico': 'adult cohort', 'expert_review': 'approved'},
    'pure noise': {'in_silico': 'xqzv', 'expert_review': 'ok'},
}
res = {k: accepts(v) for k, v in subs.items()}
for k, v in res.items():
    print(f'  {k:45s} accepted={v}')
assert all(res.values())
print('All mutually contradictory / irrelevant submissions pass: zero discriminating power.')

print()
print('=== Part 3: acceptance of junk depends on an unspecified reviewer quorum ===')


def binom_accept(n, k, p):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


p_junk = 0.10
rules = [(1, 1), (3, 1), (3, 2), (3, 3), (5, 3)]
vals = []
for n, k in rules:
    a = binom_accept(n, k, p_junk)
    vals.append(a)
    print(f'  quorum {k}-of-{n}: P(accept junk | per-reviewer pass prob {p_junk}) = {a:.5f}')
print(f'  spread across equally valid readings of the spec: {max(vals) / min(vals):.0f}x')
assert max(vals) / min(vals) > 100

print()
print('=== Part 4: no case definition, so the target prevalence varies enormously ===')
# Illustrative assumption: pediatric LDL-C ~ Normal(mean=100, sd=25) mg/dL.
mean, sd = 100.0, 25.0


def sf(x):
    z = (x - mean) / sd
    return 0.5 * math.erfc(z / math.sqrt(2))


cut = {
    'borderline 110 mg/dL': 110.0,
    'NHLBI-style high 130 mg/dL': 130.0,
    'severe 160 mg/dL': 160.0,
    'FH-screen 190 mg/dL': 190.0,
    '130 misread as mmol/L (=5027 mg/dL)': 130.0 * 38.67,
}
prev = {}
for k, v in cut.items():
    prev[k] = sf(v)
    print(f'  {k:40s} prevalence = {prev[k]:.3e}')
ratio = prev['borderline 110 mg/dL'] / prev['FH-screen 190 mg/dL']
print(f'  prevalence ratio across plausible definitions (110 vs 190): {ratio:.0f}x')
assert ratio > 1000
assert prev['130 misread as mmol/L (=5027 mg/dL)'] < 1e-100

print()
print('CONCLUSION: HLTH-20398 has no endpoint, case definition, units, comparator,')
print('threshold, executable verifier, or reviewer rule. Anything passes, so the spec is vacuous.')
