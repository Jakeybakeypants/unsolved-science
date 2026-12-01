import math

SPEC = {
    'id': 'SOC-20341',
    'title': 'A Framework for Authentic Ethical Decision Making in the Face of Grand Challenges: A Lonerganian Gradation',
    'domain': 'Social Sciences',
    'statement': 'Peer-reviewed open frontier (2021, 14 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20341',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}

print('=== CHECK 1: tier/criteria vs. scientific object ===')
title = SPEC['title'].lower()
crit = SPEC['verification']['criteria'].lower()
empirical_terms = ['assay', 'cell', 'sample', 'dataset', 'simulation', 'equation', 'measure',
                   'experiment', 'p-value', 'effect size', 'protein', 'model']
hits = [t for t in empirical_terms if t in title or t in SPEC['statement'].lower()]
print('empirical/computable terms present in title+statement:', hits)
print('tier demands lab/in-silico stages:', 'in-silico' in crit and 'lab' in crit)
print('Object is a conceptual ethics framework (Lonergan gradation): no in-silico quantity, no lab assay exists.')
print('verifier_repo is a pending placeholder:', 'pending' in SPEC['verification']['verifier_repo'])

print()
print('=== CHECK 2: statement contains no acceptance threshold ===')
stmt = SPEC['statement']
nums = []
cur = ''
for ch in stmt:
    if ch.isdigit():
        cur += ch
    else:
        if cur:
            nums.append(cur)
        cur = ''
if cur:
    nums.append(cur)
print('numbers in statement:', nums, '-> only publication metadata (year, citation count); zero pass/fail thresholds, zero reviewer count/quorum')

print()
print('=== CHECK 3: unspecified aggregation makes pass/fail arbitrary ===')

def median(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])

rules = {
    'mean>=7': lambda xs: sum(xs) / len(xs) >= 7,
    'median>=7': lambda xs: median(xs) >= 7,
    'majority(score>=6)': lambda xs: sum(1 for x in xs if x >= 6) > len(xs) / 2,
    'unanimous(score>=6)': lambda xs: all(x >= 6 for x in xs),
}
scores = [10, 10, 10, 2, 1]
res = {k: f(scores) for k, f in rules.items()}
print('same reviewer scores', scores)
for k, v in res.items():
    print('  rule', k, '->', 'PASS' if v else 'FAIL')
assert len(set(res.values())) == 2, 'rules should disagree'
print('Identical evidence is both accepted and rejected depending on an unstated rule.')

print()
print('=== CHECK 4: no reviewer independence -> contributor_local self-attestation (Sybil) ===')
honest = [3, 3, 4]
for name, f in rules.items():
    k_needed = None
    for k in range(0, 50):
        panel = honest + [10] * k
        if f(panel):
            k_needed = k
            break
    print('  honest panel', honest, 'rejects under', name, '=', not f(honest),
          '; self-supplied 10-score reviewers needed to force PASS:', k_needed)

print()
print('compute_runs_on=contributor_local + protocol_peer_review with no reviewer-identity, quorum, rubric or conflict-of-interest rule')
print('=> the contributor can supply the attestations that decide acceptance.')
print('LOOPHOLE DEMONSTRATED: tier3 lab/in-silico criteria inapplicable; verifier absent; acceptance rule undefined and gameable.')
