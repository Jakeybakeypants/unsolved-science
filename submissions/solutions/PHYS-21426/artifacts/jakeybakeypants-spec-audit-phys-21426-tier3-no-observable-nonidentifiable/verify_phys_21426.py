import math

spec = {
    'title': 'Mechanism of regulating the muscle length still remains an open question ? -- Physiological experiments of frog skeletal muscle and a mathematical model',
    'domain': 'Physical Sciences',
    'field': 'Engineering',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-21426',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2019, 0 citations) in Engineering > Biomedical Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

# Part 1: static audit of the spec text
text = (spec['criteria'] + ' ' + spec['statement']).lower()
numeric_tokens = [t for t in text.replace(',', ' ').replace('.', ' ').split() if t.isdigit()]
required_terms = ['tolerance', 'rmse', 'threshold', 'p <', 'force', 'length', 'tension', 'sarcomere', 'stimulus', 'dataset', 'parameter']
missing = [w for w in required_terms if w not in text]
print('numeric tokens in criteria+statement:', numeric_tokens)
print('observable/threshold terms missing:', missing)
print('verifier is pending path:', 'pending' in spec['verifier_repo'])
print('title is an open question with no claim:', spec['title'].count('?') == 1)
print('domain/field mismatch (Physical Sciences vs frog physiology):', spec['domain'], '|', spec['field'])

# Part 2: non-identifiability of the stage-1 'in-silico screening'
# Muscle (contractile) element in series with tendon/elastic element.
# Only the steady-state force-length observable is available.
def force(k_muscle, k_series, L, L0=30.0):
    k_eff = k_muscle * k_series / (k_muscle + k_series)
    return k_eff * (L - L0)

# Three mechanistically different models (different 'length regulation' stories)
models = {
    'stiff_muscle_soft_tendon': (400.0, 100.0),
    'soft_muscle_stiff_tendon': (100.0, 400.0),
    'matched': (160.0, 160.0 * 80.0 / (160.0 - 80.0)),
}
lengths = [28.0 + 0.1 * i for i in range(0, 80)]
ref = None
maxdiff = 0.0
for name, (km, ks) in models.items():
    keff = km * ks / (km + ks)
    curve = [force(km, ks, L) for L in lengths]
    if ref is None:
        ref = curve
    d = max(abs(a - b) for a, b in zip(curve, ref))
    maxdiff = max(maxdiff, d)
    print(name, 'k_muscle=%.1f k_series=%.1f k_eff=%.6f max|dF| vs first=%.3e' % (km, ks, keff, d))
print('max curve difference across mechanisms:', maxdiff)
assert maxdiff < 1e-9
print('PROOF: distinct mechanisms give identical outputs; any in-silico stage with no stated observable cannot discriminate, and tier3 peer review has no machine check.')
