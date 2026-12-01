import json

SPEC = {
    'id': 'PHYS-20675',
    'title': 'Grand Challenges in Bionics',
    'domain': 'Physical Sciences',
    'field': 'Engineering',
    'subfield': 'Biomedical Engineering',
    'statement': 'Peer-reviewed open frontier (2013, 11 citations) in Engineering > Biomedical Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/phys-20675',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}


def numeric_tokens(text):
    out = []
    cur = ''
    for ch in text:
        if ch.isdigit() or (ch == '.' and cur):
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out


def literal_gate(payload):
    # Literal executable reading of the criteria: stage 1 = some in-silico/analytical
    # screen exists (no observable, metric, threshold or dataset defined);
    # stage 2 = lab confirmation OR expert review (disjunction, no rubric).
    stage1 = isinstance(payload, dict)
    stage2 = True  # 'expert review' alternative has no defined acceptance rubric
    return stage1 and stage2


def main():
    v = SPEC['verification']
    crit = v['criteria']
    print('Problem:', SPEC['id'], '-', SPEC['title'])
    print('Numeric thresholds in criteria :', len(numeric_tokens(crit)))
    print('Numeric tokens in statement    :', numeric_tokens(SPEC['statement']), '(year / citation count only)')
    kw = ['bionic', 'prosthe', 'implant', 'neural', 'interface', 'limb', 'cochlear', 'retinal']
    hits = [k for k in kw if k in (SPEC['statement'] + crit).lower()]
    print('Bionics-specific terms in statement+criteria:', hits)
    print('verifier_repo is pending placeholder:', 'pending' in v['verifier_repo'])
    print('Lab stage but compute_runs_on =', v['compute_runs_on'], '(lab step cannot run locally)')
    print('Domain/field mismatch: domain', SPEC['domain'], '/ subfield', SPEC['subfield'], '(biomedical engineering is a health/life-science topic)')

    payloads = [
        {},
        {'claim': 'bionics solved'},
        {'x': 1, 'note': 'random nonsense'},
        {'result': 'a 0.0001 percent improvement on nothing'},
        {'result': 'bionic limb with 1e9 percent efficiency'},
    ]
    accepted = [literal_gate(p) for p in payloads]
    for p, a in zip(payloads, accepted):
        print('payload', json.dumps(p), '->', 'ACCEPT' if a else 'reject')
    rate = sum(accepted) / len(accepted)
    print('Acceptance rate of contradictory/empty payloads: %.0f%%' % (100 * rate))
    assert len(numeric_tokens(crit)) == 0
    assert not hits
    assert rate == 1.0
    print('PROOF: criteria define no observable, metric, threshold, or concrete problem; any dict passes.')


main()
