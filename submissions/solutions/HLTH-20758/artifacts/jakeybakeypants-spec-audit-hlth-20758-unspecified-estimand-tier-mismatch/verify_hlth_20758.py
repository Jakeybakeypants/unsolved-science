import math
from itertools import combinations

# Catalog entry fields for HLTH-20758 (copied verbatim)
SPEC = {
    'statement': 'Peer-reviewed open frontier (2011, 0 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20758',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Part 1: the spec fixes no estimand, endpoint, population, threshold or test.
text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
required_terms = ['atrial fibrillation', 'recurrence', 'hazard', 'risk ratio', 'odds ratio',
                  'confidence interval', 'alpha', 'p <', 'p<', 'endpoint', 'ace inhibitor',
                  'arb', 'follow-up', 'inclusion', 'random-effects', 'fixed-effect', 'heterogeneity']
missing = [t for t in required_terms if t not in text]
has_digit_threshold = any(ch.isdigit() for ch in SPEC['criteria'])
print('Spec terms needed to define a verifiable claim but absent:', len(missing), 'of', len(required_terms))
print('Criteria contains any numeric acceptance threshold:', has_digit_threshold)
print('Verifier is pending (no executable check):', 'pending' in SPEC['verifier_repo'])
assert len(missing) == len(required_terms) and not has_digit_threshold

# The title's clinical question (RAS inhibitors, secondary prevention of AF)
# is a clinical-trial/meta-analysis question. Tier-3 'experimental lab
# confirmation' has no assay, model system or readout to bind to.
print('Tier says lab confirmation; question is a clinical effect estimate with no lab observable defined')

# Part 2: because the pooled estimand is unspecified, a 'passing' result can be
# manufactured either way. Synthetic illustrative trials (log RR, SE); NOT real data.
trials = {
    'A': (-0.60, 0.20), 'B': (-0.50, 0.25), 'C': (-0.45, 0.22), 'D': (-0.10, 0.15),
    'E': (0.05, 0.12), 'F': (0.10, 0.10), 'G': (0.30, 0.20), 'H': (0.40, 0.18),
}

def pval(z):
    return math.erfc(abs(z) / math.sqrt(2))

def fixed(names):
    w = [1 / trials[n][1] ** 2 for n in names]
    m = sum(wi * trials[n][0] for wi, n in zip(w, names)) / sum(w)
    se = math.sqrt(1 / sum(w))
    return m, se, pval(m / se)

def dl(names):
    y = [trials[n][0] for n in names]
    v = [trials[n][1] ** 2 for n in names]
    w = [1 / vi for vi in v]
    mf = sum(wi * yi for wi, yi in zip(w, y)) / sum(w)
    q = sum(wi * (yi - mf) ** 2 for wi, yi in zip(w, y))
    k = len(y)
    c = sum(w) - sum(wi * wi for wi in w) / sum(w)
    tau2 = max(0.0, (q - (k - 1)) / c)
    ws = [1 / (vi + tau2) for vi in v]
    m = sum(wi * yi for wi, yi in zip(ws, y)) / sum(ws)
    se = math.sqrt(1 / sum(ws))
    i2 = max(0.0, (q - (k - 1)) / q) if q > 0 else 0.0
    return m, se, pval(m / se), q, tau2, i2

allnames = list(trials)
m, se, p = fixed(allnames)
print('\nAll 8 trials fixed-effect: RR=%.3f p=%.3f' % (math.exp(m), p))
mr, ser, pr, q, tau2, i2 = dl(allnames)
print('All 8 trials random-effects: RR=%.3f p=%.3f Q=%.1f tau2=%.3f I2=%.0f%%' % (math.exp(mr), pr, q, tau2, 100 * i2))
assert p > 0.05 and pr > 0.05

ben = ['A', 'B', 'C']
harm = ['F', 'G', 'H']
mb, sb, pb = fixed(ben)
mh, sh, ph = fixed(harm)
print('Subset A,B,C (selected inclusion): RR=%.3f p=%.5f -> significant BENEFIT' % (math.exp(mb), pb))
print('Subset F,G,H (selected inclusion): RR=%.3f p=%.4f -> significant HARM' % (math.exp(mh), ph))
assert pb < 0.05 and mb < 0 and ph < 0.05 and mh > 0

nb = nh = tot = 0
for r in range(3, 9):
    for s in combinations(allnames, r):
        tot += 1
        mm, ss, pp = fixed(s)
        if pp < 0.05 and mm < 0:
            nb += 1
        if pp < 0.05 and mm > 0:
            nh += 1
print('Of %d inclusion subsets (k>=3): %d significant benefit, %d significant harm, %d null' % (tot, nb, nh, tot - nb - nh))
assert nb > 0 and nh > 0
print('\nCONCLUSION: with no prespecified endpoint/inclusion/model/threshold, the same evidence base yields opposite "verified" conclusions; peer-review adapter has no objective check.')
