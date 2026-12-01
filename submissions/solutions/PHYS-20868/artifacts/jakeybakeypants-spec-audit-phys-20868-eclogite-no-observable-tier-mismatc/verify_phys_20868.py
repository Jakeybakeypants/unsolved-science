import json, math

# PHYS-20868 spec as catalogued (fields relevant to the audit)
spec = {
    'title': 'Oceanic-type high-temperature eclogites from Hainan Island, South China: General characteristics and unsolved problems',
    'statement': 'Peer-reviewed open frontier (2021, 11 citations) in Earth & Planetary Sciences > Geology & Geochemistry. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-20868',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

# ---- Part 1: the operative text contains no problem content ----
terms = ['eclogite', 'hainan', 'garnet', 'omphacite', 'pressure', 'temperature', 'p-t',
         'zircon', 'u-pb', 'metamorphic', 'subduction', 'oceanic', 'kbar', 'threshold',
         'tolerance', 'dataset', 'sample', 'unit', 'calibration']
op_text = (spec['statement'] + ' ' + spec['criteria']).lower()
hits = [t for t in terms if t in op_text]
title_hits = [t for t in terms if t in spec['title'].lower()]
print('Domain/observable terms in statement+criteria:', len(hits), hits)
print('Domain terms only in title:', title_hits)
assert len(hits) == 0
print('verifier_repo is a pending placeholder:', 'pending' in spec['verifier_repo'])
print('compute_runs_on=contributor_local but criteria demand lab confirmation of rock samples:',
      spec['compute_runs_on'] == 'contributor_local' and 'lab confirmation' in spec['criteria'])

# ---- Part 2: the underlying topic is not identifiable without a stated calibration ----
# Illustrative, SYNTHETIC garnet-clinopyroxene Fe-Mg exchange thermometry using the
# Ellis & Green (1979) form:
# T(K) = (3104*XCa_gt + 3030 + 10.86*P_kbar) / (ln KD + 1.9034)
# The composition is not data from the source paper. It shows how the label
# 'high-temperature eclogite' depends on choices the spec leaves open.
XCA = 0.20
FE_MG_GT = 1.00
FE_TOT_MG_CPX = 0.25

def T_C(P_kbar, fe3_frac):
    fe2_mg_cpx = FE_TOT_MG_CPX * (1.0 - fe3_frac)
    kd = FE_MG_GT / fe2_mg_cpx
    T_K = (3104 * XCA + 3030 + 10.86 * P_kbar) / (math.log(kd) + 1.9034)
    return T_K - 273.15

print('\nT (C) by pressure (rows, kbar) and cpx Fe3+/Fe_total (cols)')
f_list = [0.0, 0.1, 0.2, 0.3, 0.4]
print('P\\f3 ' + ''.join('%8.1f' % f for f in f_list))
vals = []
for P in [10, 15, 20, 30]:
    row = [T_C(P, f) for f in f_list]
    vals += row
    print('%4d ' % P + ''.join('%8.0f' % t for t in row))

spread = max(vals) - min(vals)
print('\nSame mineral compositions, T spread from unstated choices: %.0f C' % spread)

threshold = 800.0  # spec gives no numeric definition of 'high-temperature'
labels = {T_C(20, f) >= threshold for f in f_list}
print('At P=20 kbar, threshold %.0f C yields both classes:' % threshold, labels == {True, False})
assert spread > 150 and labels == {True, False}
print('Result: identical rock data gives both HT and not-HT depending on unstated Fe3+/P/calibration.')
