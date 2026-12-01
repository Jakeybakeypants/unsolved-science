import math

SPEC = {
    'id': 'SOC-20181',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'statement': 'Peer-reviewed open frontier (2016, 123 citations) in Business & Management > Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20181',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}


def part1_static_checks():
    v = SPEC['verification']
    crit = v['criteria']
    stmt = SPEC['statement']
    has_digit_in_criteria = any(ch.isdigit() for ch in crit)
    names_observable = any(w in stmt.lower() for w in ('maximize', 'minimize', 'estimate', 'prove', 'show that', 'bound'))
    print('[1] static spec checks')
    print('    tier            :', v['tier'])
    print('    adapter         :', v['adapter'], '(human review, no machine-checkable payload)')
    print('    verifier_repo   :', v['verifier_repo'], '(pending)')
    print('    numeric thresholds in criteria:', has_digit_in_criteria)
    print('    statement names a concrete observable/target:', names_observable)
    print('    domain/field    :', SPEC['domain'], '/', SPEC['field'], '(no wet-lab system exists)')
    assert v['tier'] == 'tier3_hybrid_lab'
    assert 'experimental lab confirmation' in crit
    assert not has_digit_in_criteria
    assert not names_observable
    assert 'pending' in v['verifier_repo']


# Two equally defensible in-silico formalizations of 'coordinated exploration by a
# consortium': S sites, one needle (grand-challenge solution), M members, T probes each.
# Uncoordinated: independent uniform probes with replacement (duplicated effort).
# Coordinated (advocacy group partitions the space): no duplicates, but overhead o
# removes a fraction o of the probe budget. Both are exact closed forms.

def p_uncoordinated(S, M, T):
    return 1.0 - (1.0 - 1.0 / S) ** (M * T)


def p_coordinated(S, M, T, o):
    return min(1.0, M * T * (1.0 - o) / S)


def part2_sign_flip():
    print('[2] advocacy effect = P(find needle | coordinated) - P(find needle | uncoordinated)')
    S = 1000
    configs = [(10, 10), (10, 100)]
    overheads = [0.0, 0.02, 0.05, 0.10, 0.20, 0.40, 0.50]
    flips = 0
    for (M, T) in configs:
        load = M * T / S
        pu = p_uncoordinated(S, M, T)
        breakeven = 1.0 - S * pu / (M * T)
        print('    S=%d M=%d T=%d load=%.2f  P_unc=%.4f  break-even overhead o*=%.4f' % (S, M, T, load, pu, breakeven))
        signs = []
        for o in overheads:
            pc = p_coordinated(S, M, T, o)
            eff = pc - pu
            signs.append(eff > 0)
            print('       o=%.2f  P_coord=%.4f  effect=%+.4f  -> advocacy %s' % (o, pc, eff, 'HELPS' if eff > 0 else 'HURTS'))
        if any(signs) and not all(signs):
            flips += 1
    assert flips == len(configs), 'expected a sign flip in every configuration'
    print('    => with the SAME landscape and consortium, the verdict on advocacy groups flips')
    print('       purely on an unspecified overhead parameter; the spec fixes none.')


def part3_two_valid_answers():
    print('[3] two submissions that both satisfy the stated stage-1 criterion')
    S, M, T = 1000, 10, 100
    a = p_coordinated(S, M, T, 0.0) - p_uncoordinated(S, M, T)
    b = p_coordinated(S, M, T, 0.5) - p_uncoordinated(S, M, T)
    print('    submission A (o=0.0): effect = %+.4f -> claims advocacy groups help' % a)
    print('    submission B (o=0.5): effect = %+.4f -> claims advocacy groups hurt' % b)
    assert a > 0 > b
    print('    Both are reproducible in-silico, and nothing in criteria/adapter rejects either.')
    print('    Stage 2 (lab confirmation or expert review) is unfalsifiable: no lab exists for')
    print('    this domain, and the review path is an unspecified human judgment.')


if __name__ == '__main__':
    part1_static_checks()
    part2_sign_flip()
    part3_two_valid_answers()
    print('RESULT: SOC-20181 has no formal target, unidentifiable parameters, and a tier/verifier mismatch.')
