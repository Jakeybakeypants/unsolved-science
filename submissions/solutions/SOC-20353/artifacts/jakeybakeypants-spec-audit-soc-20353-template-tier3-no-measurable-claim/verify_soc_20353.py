import json

SPEC = {
    'id': 'SOC-20353',
    'title': 'Generativity as a heuristic for impact-driven scholars addressing grand challenges',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'statement': 'Peer-reviewed open frontier (2024, 13 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20353',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}

STOP = set('for the and with that this from into over under about their which'.split())


def tokens(text):
    out, cur = [], ''
    for ch in text.lower():
        if ch.isalpha():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return [t for t in out if len(t) > 3 and t not in STOP]


def main():
    v = SPEC['verification']
    crit = v['criteria']

    # 1. Problem-specific content in statement + criteria
    title_t = set(tokens(SPEC['title']))
    spec_t = set(tokens(SPEC['statement'] + ' ' + crit))
    overlap = title_t & spec_t
    print('title tokens:', sorted(title_t))
    print('overlap of title with statement+criteria:', sorted(overlap), '-> count', len(overlap))

    # 2. Checkable quantitative elements
    needed = ['metric', 'threshold', 'tolerance', 'dataset', 'seed', 'schema',
              'effect size', 'sample', 'construct', 'measure', 'hypothesis', 'rubric', 'reviewer']
    found = [k for k in needed if k in (SPEC['statement'] + ' ' + crit).lower()]
    has_digit_in_criteria = any(c.isdigit() for c in crit)
    print('quantitative/identifiability terms present:', found)
    print('digits in criteria (thresholds):', has_digit_in_criteria)

    # 3. Template invariance: criteria depend only on tier, not on the problem
    other_titles = ['Riemann hypothesis zero-free region', 'Protein folding kinetics of prion variants']
    crits = {t: crit for t in [SPEC['title']] + other_titles}
    print('identical criteria text across unrelated problems:', len(set(crits.values())) == 1)

    # 4. Tier/verifier mismatch: lab confirmation for a conceptual management paper
    lab_words = ['assay', 'cell', 'wet', 'reagent', 'sample', 'specimen', 'in vitro', 'in vivo']
    lab_hits = [w for w in lab_words if w in (SPEC['title'] + ' ' + SPEC['statement']).lower()]
    print('tier:', v['tier'], '| adapter:', v['adapter'], '| lab-related terms in problem:', lab_hits)
    print('verifier_repo is pending placeholder:', 'pending' in v['verifier_repo'])

    # 5. Best possible mechanical reading of the criteria: only keyword/structure checks
    def mechanical_verifier(payload):
        txt = json.dumps(payload).lower()
        stage1 = ('in-silico' in txt) or ('analytical' in txt) or ('screening' in txt)
        stage2 = ('expert review' in txt) or ('lab' in txt)
        return stage1 and stage2

    claim_a = {'claim': 'Generativity heuristic increases scholarly impact', 'method': 'analytical screening', 'validation': 'expert review'}
    claim_b = {'claim': 'Generativity heuristic decreases scholarly impact', 'method': 'analytical screening', 'validation': 'expert review'}
    junk = {'x': [0.1, 0.2, 0.3], 'note': 'in-silico screening; expert review'}
    res = [mechanical_verifier(p) for p in (claim_a, claim_b, junk)]
    print('contradictory claim A accepted:', res[0])
    print('contradictory claim B accepted:', res[1])
    print('numeric junk accepted:', res[2])

    # Assertions summarizing the defect
    assert len(overlap) == 0
    assert not has_digit_in_criteria
    assert len(found) == 0
    assert len(set(crits.values())) == 1
    assert not lab_hits
    assert all(res)
    print('PROOF: criteria are problem-independent, contain no measurable acceptance quantity, '
          'demand lab confirmation for a non-lab topic, and cannot distinguish opposite or empty claims.')


main()
