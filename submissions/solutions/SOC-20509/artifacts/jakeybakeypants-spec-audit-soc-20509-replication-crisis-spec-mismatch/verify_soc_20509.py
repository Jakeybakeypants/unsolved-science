import math
import random

# Stdlib-only reproduction: no third-party imports, so it runs in any Python 3.12.

SPEC = {
    'title': 'The Replication Crisis and Open Science in Psychology - Progress and Yet Unsolved Problems',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Information Systems & Digital Business',
    'statement': 'Peer-reviewed open frontier (2018, 2 citations) in Business & Management > Information Systems & Digital Business. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== Check 1: title vs field/subfield classification ===')
title_l = SPEC['title'].lower()
class_l = (SPEC['field'] + ' ' + SPEC['subfield']).lower()
print('title mentions psychology  :', 'psychology' in title_l)
print('classification mentions psychology:', 'psychology' in class_l)
print('classification mentions replication/open science:',
      any(k in class_l for k in ('replication', 'open science', 'meta')))
assert 'psychology' in title_l and 'psychology' not in class_l

print('\n=== Check 2: quantitative content of statement + criteria ===')
text = SPEC['statement'] + ' ' + SPEC['criteria']
# The only digits are bibliographic (2018, 2 citations), not acceptance thresholds.
digits = [t for t in text.replace(',', ' ').replace('(', ' ').replace(')', ' ').split()
          if any(c.isdigit() for c in t)]
print('numeric tokens found:', digits)
threshold_words = ('threshold', 'at least', 'at most', 'p <', 'effect size',
                   'confidence', 'tolerance', 'error', 'rate', 'alpha', 'power')
print('threshold/metric words present:', [w for w in threshold_words if w in text.lower()])
assert not [w for w in threshold_words if w in text.lower()]

print('\n=== Check 3: tier3_hybrid_lab applicability ===')
print('Problem is meta-science / statistics of published studies; no wet-lab assay exists.')
print('Stage 2 is the disjunction "lab confirmation OR expert review", so the lab arm is vacuous.')

# Literal verifier: implements ONLY what the criteria text says.
# Stage 1: analysis script is reproducible (same output on re-run).
# Stage 2: some reviewer signs off (the criteria set no rubric and no threshold).
def literal_verifier(claim_fn, seed, reviewer_signs_off=True):
    a = claim_fn(seed)
    b = claim_fn(seed)
    stage1 = (a == b)
    stage2 = bool(reviewer_signs_off)
    return stage1 and stage2, a

def simulated_replication_rate(seed, n_studies=60, d=0.3, n=25):
    # Same true effect, same design, only the seed differs.
    # Original study is 'published' if z>1.96. A replication is 'successful' if z>1.96 again.
    rng = random.Random(seed)
    ncp = d * math.sqrt(n / 2.0)
    sig = 0
    rep = 0
    for _ in range(n_studies):
        z1 = rng.gauss(ncp, 1.0)
        if z1 > 1.96:
            sig += 1
            z2 = rng.gauss(ncp, 1.0)
            if z2 > 1.96:
                rep += 1
    if sig == 0:
        return 0.0
    return round(rep / sig, 4)

print('\n=== Check 4: fixed-seed cherry-picking passes the literal verifier ===')
rates = {s: simulated_replication_rate(s) for s in range(300)}
lo_seed = min(rates, key=lambda s: rates[s])
hi_seed = max(rates, key=lambda s: rates[s])
lo_ok, lo_val = literal_verifier(simulated_replication_rate, lo_seed)
hi_ok, hi_val = literal_verifier(simulated_replication_rate, hi_seed)
mean_rate = sum(rates.values()) / len(rates)
print(f'mean replication rate over 300 seeds (same true effect): {mean_rate:.3f}')
print(f'seed {lo_seed}: claimed replication rate = {lo_val:.3f} -> verifier pass = {lo_ok}')
print(f'seed {hi_seed}: claimed replication rate = {hi_val:.3f} -> verifier pass = {hi_ok}')
spread = hi_val - lo_val
print(f'spread between two accepted contradictory claims: {spread:.3f}')
assert lo_ok and hi_ok and spread > 0.3

# A trivial constant claim is also accepted: reproducible, and no threshold to fail.
trivial_ok, _ = literal_verifier(lambda s: 'replication crisis is solved', 0)
print('trivial constant claim passes literal verifier:', trivial_ok)
assert trivial_ok

print('\nCONCLUSION: SOC-20509 has (a) a field/subfield misclassification (psychology paper filed under')
print('Business & Management / Information Systems), (b) no concrete problem or quantitative acceptance')
print('criterion, (c) a tier3_hybrid_lab / protocol_peer_review tier whose lab arm is vacuous, and')
print('(d) a reproducibility-only stage 1 that accepts contradictory, seed-cherry-picked claims.')
