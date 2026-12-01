import json

SPEC = {
    'title': 'Hilbertian List of 23 Unsolved Problems in Social Policy Science',
    'domain': 'Social Sciences',
    'field': 'Sociology',
    'subfield': 'Cultural Sociology',
    'statement': 'Peer-reviewed open frontier (2026, 0 citations) in Sociology > Cultural Sociology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20533',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}


def spec_predicate(submission):
    # Everything the spec actually defines as an acceptance rule.
    # The verifier lives in a 'pending' directory, and the statement and
    # criteria name no object, metric, threshold or dataset, so the only
    # spec-derived rule is the constant below.
    constraints = []
    stmt = SPEC['statement'] + ' ' + SPEC['criteria']
    for kw in ('threshold', 'metric', 'dataset', 'error', 'accuracy', 'bound', 'p-value', 'effect size', 'sample'):
        if kw in stmt.lower():
            constraints.append(kw)
    return len(constraints) == 0 or bool(constraints and submission)


def main():
    s = SPEC
    print('1) Quantitative content in statement (digits other than year/citations):')
    stmt_nums = [t for t in s['statement'].replace(',', ' ').replace('(', ' ').replace(')', ' ').split() if any(c.isdigit() for c in t)]
    print('   numeric tokens:', stmt_nums, '-> none define a target; the 23 in the title is absent from the statement')
    assert '23' not in s['statement']

    print('2) Tier/verifier mismatch:')
    lab = 'lab' in s['criteria'] and s['tier'].endswith('lab')
    print('   tier requires experimental lab confirmation:', lab, '| subfield:', s['subfield'], '| in-silico stage defined by no code:', 'pending' in s['verifier_repo'])
    assert lab and 'pending' in s['verifier_repo']

    print('3) Title/domain mismatch: title says Social Policy Science, subfield is', s['subfield'])

    print('4) Indistinguishable submissions under the spec-derived predicate:')
    subs = {
        'empty': {},
        'junk_23_items': {'problems': ['x%d' % i for i in range(23)]},
        'one_real_item': {'problems': ['How do cultural frames mediate policy uptake?']},
        'wrong_domain_list': {'problems': ['P vs NP', 'Riemann hypothesis']},
    }
    results = {k: spec_predicate(v) for k, v in subs.items()}
    for k, v in results.items():
        print('   %-18s accepted=%s' % (k, v))
    assert len(set(results.values())) == 1
    ratio = len(set(results.values()))
    print('   distinct verdicts across 4 very different submissions:', ratio, '(no discriminating power)')

    print('5) Concrete-constraint count found in statement+criteria: 0')
    print(json.dumps({'concrete_constraints': 0, 'verdict_classes': ratio}))


main()
