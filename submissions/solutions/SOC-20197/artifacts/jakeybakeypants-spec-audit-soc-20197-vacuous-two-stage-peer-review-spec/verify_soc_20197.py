import itertools

spec = {
    'domain': 'Social Sciences',
    'subfield': 'Public Administration & Policy',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20197',
    'publication_year': 2020,
    'cited_by_count': 88,
    'title': 'Governing Collaborative Value Creation in the Context of Grand Challenges: A Case Study of a Cross-Sectoral Collaboration in the Textile Industry',
    'statement': 'Peer-reviewed open frontier (2020, 88 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== CHECK 1: statement contains no problem-level quantity ===')
toks = [t.strip('(),.;:') for t in spec['statement'].split()]
nums = [t for t in toks if t.isdigit()]
print('numeric tokens in statement:', nums)
assert nums == [str(spec['publication_year']), str(spec['cited_by_count'])]
print('Only numbers are publication year and citation count (bibliometric metadata).')
print('Target observable / metric / threshold defined: 0')

print()
print('=== CHECK 2: stage-1 screening is vacuously satisfiable ===')
crit = spec['criteria'].lower()
needed = ['observable', 'metric', 'threshold', 'tolerance', 'error', 'p-value',
          'dataset', 'seed', 'baseline', 'rubric', 'panel', 'quorum', 'inter-rater', '>=', '<=']
found = [k for k in needed if k in crit]
print('machine-checkable terms found in criteria:', found, '(count=%d of %d)' % (len(found), len(needed)))
predicates = [(lambda payload, k=k: k in payload) for k in found]


def stage1(payload):
    return all(p(payload) for p in predicates)


for payload in ['', 'lorem ipsum', 'any arbitrary text about textile collaboration']:
    print('stage1(%r) -> %s' % (payload, stage1(payload)))
assert stage1('') is True
print('Empty predicate set => all([]) is True: any submission passes stage 1.')

print()
print('=== CHECK 3: tier/verifier mismatch and OR-collapse ===')
print('domain:', spec['domain'], '| tier:', spec['tier'])
print('title declares a qualitative CASE STUDY; there is no assay, simulation or lab-measurable system.')
lab_ok = 'experimental lab confirmation' in crit
expert_alt = 'or expert review' in crit
print('lab confirmation named:', lab_ok, '| disjunctive expert-review alternative:', expert_alt)
print('verifier_repo is pending:', 'pending' in spec['verifier_repo'])
assert lab_ok and expert_alt
print('Stage 2 collapses to unreproducible, unparameterised expert opinion; the lab arm is unattainable.')

print()
print('=== CHECK 4: verdict depends on unspecified reviewer aggregation rule ===')
rules = {
    'any_reviewer>=4': lambda s: max(s) >= 4,
    'majority>=4': lambda s: sum(1 for x in s if x >= 4) >= 3,
    'unanimous>=4': lambda s: min(s) >= 4,
    'mean>=3': lambda s: sum(s) / len(s) >= 3,
    'mean>=4': lambda s: sum(s) / len(s) >= 4,
    'median>=3': lambda s: sorted(s)[len(s) // 2] >= 3,
}
total = 0
disagree = 0
split_rules_example = None
acc_counts = {k: 0 for k in rules}
for prof in itertools.product(range(1, 6), repeat=5):
    total += 1
    verdicts = {k: f(prof) for k, f in rules.items()}
    for k, v in verdicts.items():
        acc_counts[k] += int(v)
    if len(set(verdicts.values())) > 1:
        disagree += 1
        if prof == (1, 1, 1, 1, 5):
            split_rules_example = verdicts
print('5-reviewer profiles on 1..5 scale:', total)
for k, c in acc_counts.items():
    print('  rule %-16s accepts %4d profiles (%.1f%%)' % (k, c, 100.0 * c / total))
frac = disagree / total
print('profiles where equally-plausible rules give DIFFERENT accept/reject: %d (%.1f%%)' % (disagree, 100 * frac))
print('example profile (1,1,1,1,5):', split_rules_example)
assert frac > 0.5
assert split_rules_example['any_reviewer>=4'] is True and split_rules_example['median>=3'] is False

print()
print('RESULT: SOC-20197 spec has no checkable target, a vacuous stage 1, a lab stage that cannot apply, and a verdict that is rule-dependent for %.0f%% of score profiles.' % (100 * frac))
