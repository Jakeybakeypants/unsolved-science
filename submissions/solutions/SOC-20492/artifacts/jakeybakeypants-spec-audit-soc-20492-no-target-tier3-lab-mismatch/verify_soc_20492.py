import json

spec = {
    'title': 'Cost-effectiveness studies in the evaluation of mental health services in the community: current knowledge and unsolved problems',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20492',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (1995, 7 citations) in Psychology > Clinical Psychology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

# Check 1: the statement and criteria define no checkable quantity.
quant_terms = ['icer', 'qaly', 'threshold', 'discount', 'perspective', 'horizon', 'cost per', 'dataset', 'tolerance']
text = (spec['statement'] + ' ' + spec['criteria']).lower()
missing = [t for t in quant_terms if t not in text]
print('Quantitative terms absent from statement+criteria:', len(missing), 'of', len(quant_terms))
assert len(missing) == len(quant_terms)

# Check 2: tier/verifier mismatch. A health-economics review cannot be wet-lab confirmed.
print('tier =', spec['tier'], '| criteria demand experimental lab confirmation:', 'lab confirmation' in spec['criteria'])
print('verifier is placeholder:', 'pending' in spec['verifier_repo'])

# Check 3: unspecified parameters flip the cost-effectiveness verdict on identical data.
hospital = {'health_cost': 20000.0, 'informal_cost': 8000.0, 'qaly': 0.60}
community = {'health_cost': 15000.0, 'informal_cost': 16000.0, 'qaly': 0.65}

def verdict(perspective, wtp):
    if perspective == 'health_system':
        dc = community['health_cost'] - hospital['health_cost']
    else:
        dc = (community['health_cost'] + community['informal_cost']) - (hospital['health_cost'] + hospital['informal_cost'])
    de = community['qaly'] - hospital['qaly']
    nmb = wtp * de - dc
    icer = dc / de
    return dc, de, icer, nmb, nmb > 0

results = {}
for persp in ('health_system', 'societal'):
    for wtp in (30000.0, 100000.0):
        dc, de, icer, nmb, ok = verdict(persp, wtp)
        results[(persp, wtp)] = ok
        print(f'perspective={persp:13s} WTP={wtp:8.0f} dCost={dc:8.0f} dQALY={de:.2f} ICER={icer:9.0f} NMB={nmb:8.0f} cost_effective={ok}')

verdicts = set(results.values())
print('Distinct verdicts from the same data:', sorted(verdicts))
assert verdicts == {True, False}
print('PROOF: identical data yields opposite conclusions depending on perspective/threshold, none fixed by the spec.')
