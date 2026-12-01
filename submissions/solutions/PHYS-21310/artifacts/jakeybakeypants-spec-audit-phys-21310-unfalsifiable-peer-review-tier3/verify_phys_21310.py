import math

spec = {
    'title': 'Open questions on the road to reliable predictions of cladding integrity',
    'statement': 'Peer-reviewed open frontier (2018, 3 citations) in Materials Science > Materials Characterization & Analysis. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'compute_runs_on': 'contributor_local',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

text = (spec['statement'] + ' ' + spec['criteria']).lower()

required = ['observable', 'threshold', 'tolerance', 'dataset', 'seed', 'burnup', 'hydrogen',
            'temperature', 'strain', 'reference value', 'units', 'minimum number of reviewers']
missing = [t for t in required if t not in text]
print('required quantitative elements:', len(required))
print('missing from statement+criteria:', len(missing), missing)

digits = [c for c in spec['criteria'] if c.isdigit()]
print('numeric characters in verification.criteria:', len(digits))

# Stage 2 is 'lab confirmation OR expert review'; stage 1 has no metric.
def spec_passes(sub):
    stage1 = bool(sub.get('in_silico_run'))
    stage2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return stage1 and stage2

# Two physically contradictory claims about the same cladding, 10x apart.
sub_a = {'claim_failure_hoop_strain_pct': 1.0, 'in_silico_run': True,
         'lab_confirmation': False, 'expert_review': True}
sub_b = {'claim_failure_hoop_strain_pct': 10.0, 'in_silico_run': True,
         'lab_confirmation': False, 'expert_review': True}
sub_c = {'claim_failure_hoop_strain_pct': float('nan'), 'in_silico_run': True,
         'lab_confirmation': False, 'expert_review': True}

ra, rb, rc = spec_passes(sub_a), spec_passes(sub_b), spec_passes(sub_c)
print('claim 1.0% passes:', ra)
print('claim 10.0% passes:', rb)
print('claim NaN passes:', rc)
ratio = sub_b['claim_failure_hoop_strain_pct'] / sub_a['claim_failure_hoop_strain_pct']
print('claims differ by factor', ratio, 'yet both accepted; NaN finite?', math.isfinite(sub_c['claim_failure_hoop_strain_pct']))

mismatch = spec['tier'] == 'tier3_hybrid_lab' and spec['compute_runs_on'] == 'contributor_local'
print('tier3 lab tier with contributor_local compute (no automated check possible):', mismatch)

ok = len(missing) > 0 and ra and rb and rc and mismatch
print('LOOPHOLE CONFIRMED' if ok else 'not confirmed')
