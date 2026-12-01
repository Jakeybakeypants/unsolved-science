import json

spec = {
    'title': "After the Reform of art. 18 of the Italian Statute of Workers: Judge's Decisions between Allegations and Rules of Evidence. Open Questions",
    'domain': 'Social Sciences',
    'field': 'Political Science',
    'subfield': 'Public Administration & Policy',
    'statement': 'Peer-reviewed open frontier (2014, 2 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20697',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}


def toks(s):
    out = []
    cur = ''
    for ch in s.lower():
        if ch.isalnum():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out


print('=== Check 1: problem-specific content in statement + criteria ===')
specific = {'italian', 'statute', 'workers', 'art', '18', 'judge', 'judges', 'evidence',
            'allegations', 'reform', 'rules', 'decisions'}
body = set(toks(spec['statement'] + ' ' + spec['criteria']))
overlap = sorted(specific & body)
print('title-specific tokens present in statement/criteria:', overlap)
assert len(overlap) == 0

print('=== Check 2: measurable acceptance quantities in criteria ===')
nums = [t for t in toks(spec['criteria']) if any(c.isdigit() for c in t)]
print('numeric thresholds / tolerances in criteria:', len(nums))
assert len(nums) == 0

print('=== Check 3: tier/domain mismatch ===')
lab_terms = [w for w in ('experimental', 'lab', 'in-silico') if w in spec['criteria'].lower()]
print('wet-lab / in-silico terms demanded:', lab_terms)
print('domain:', spec['domain'], '| title concerns a statutory/procedural legal-evidence question')
print('verifier_repo is a pending placeholder:', 'pending' in spec['verifier_repo'])
assert lab_terms and 'pending' in spec['verifier_repo']

print('=== Check 4: criteria-as-written cannot discriminate submissions ===')


def stage1_screen(payload):
    # The only machine-checkable content in the criteria is 'reproducible screening'.
    # No dataset, metric, or threshold is defined, so this is non-emptiness at best.
    return bool(payload)


def stage2_lab_confirmation(payload):
    # No assayable entity exists for a legal-procedure question; the 'or expert review'
    # branch is an unconstrained human judgement with no rubric.
    return True


subs = {
    'A_reform_increased_reinstatement': {'claim': 'Post-reform judges order reinstatement more often'},
    'B_reform_decreased_reinstatement': {'claim': 'Post-reform judges order reinstatement less often'},
    'C_irrelevant_junk': {'x': 1},
    'D_no_data_assertion': {'claim': 'Burden of proof is irrelevant', 'data': None},
}
results = {k: stage1_screen(v) and stage2_lab_confirmation(v) for k, v in subs.items()}
for k, v in results.items():
    print(k, '->', 'PASS' if v else 'FAIL')
assert results['A_reform_increased_reinstatement'] and results['B_reform_decreased_reinstatement']
assert all(results.values())
print('Mutually contradictory and irrelevant submissions are all accepted: the spec does not identify a unique target or a falsifiable acceptance test.')
print(json.dumps({'loophole_confirmed': True}))
