import math
import random

# Audit of HLTH-20396 (AF and flutter), tier3_hybrid_lab / protocol_peer_review.
# Criteria text: 'reproducible in-silico / analytical screening followed by
# experimental lab confirmation OR expert review.'
# Stdlib only.


def two_prop_p(x1, n1, x2, n2):
    p1 = x1 / n1
    p2 = x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    z = (p1 - p2) / se
    return math.erfc(abs(z) / math.sqrt(2))


# ---- Part 1: the literal criteria have no endpoint, threshold, population or data ----
def literal_verdict(sub):
    # Only quantities the criteria text actually mentions.
    stage1 = sub.get('in_silico_reproducible') is True
    stage2 = (sub.get('lab_confirmation') is True) or (sub.get('expert_review') is True)
    return stage1 and stage2


claim_a = {'claim': 'Drug X reduces AF recurrence', 'in_silico_reproducible': True, 'expert_review': True}
claim_b = {'claim': 'Drug X increases AF recurrence', 'in_silico_reproducible': True, 'expert_review': True}
claim_empty = {'in_silico_reproducible': True, 'expert_review': True}
print('Part 1: literal criteria verdicts (no endpoint/threshold/data required)')
print('  claim A (benefit)      ->', literal_verdict(claim_a))
print('  claim B (harm)         ->', literal_verdict(claim_b))
print('  claim with no content  ->', literal_verdict(claim_empty))
assert literal_verdict(claim_a) and literal_verdict(claim_b) and literal_verdict(claim_empty)
print('  Mutually contradictory and empty claims all PASS; no wet-lab stage is needed (OR).')

# ---- Part 2: seed overfitting; no pre-registered seed, N, alpha, or multiplicity rule ----
N = 200
TRUE_RATE = 0.40  # identical in both arms: the treatment has ZERO effect


def null_trial(seed):
    rng = random.Random(seed)
    x1 = sum(1 for _ in range(N) if rng.random() < TRUE_RATE)
    x2 = sum(1 for _ in range(N) if rng.random() < TRUE_RATE)
    return x1, x2, two_prop_p(x1, N, x2, N)


hits = []
for s in range(1000):
    x1, x2, p = null_trial(s)
    if p < 0.05:
        hits.append((s, x1, x2, p))
print()
print('Part 2: in-silico screen of a null treatment (true effect = 0) over 1000 seeds')
print('  seeds with p<0.05: %d / 1000 (%.1f%%)' % (len(hits), 100.0 * len(hits) / 1000))
s, x1, x2, p = hits[0]
r1 = null_trial(s)
r2 = null_trial(s)
print('  cherry-picked seed %d: control events %d/%d, treated %d/%d, p=%.4f' % (s, x1, N, x2, N, p))
print('  re-running same seed is bit-identical (counts as reproducible):', r1 == r2)
assert len(hits) > 20 and r1 == r2 and p < 0.05

# ---- Part 3: AF and flutter are conflated; a pooled endpoint hides a null AF effect ----
n_af = 300
n_fl = 100
ctrl_rate = 0.50
# AF: no effect. Flutter (CTI-dependent, ablation-sensitive): large effect.
af_ctrl = round(n_af * ctrl_rate)
af_trt = round(n_af * ctrl_rate)
fl_ctrl = round(n_fl * ctrl_rate)
fl_trt = round(n_fl * 0.10)
p_af = two_prop_p(af_ctrl, n_af, af_trt, n_af)
p_fl = two_prop_p(fl_ctrl, n_fl, fl_trt, n_fl)
p_pool = two_prop_p(af_ctrl + fl_ctrl, n_af + n_fl, af_trt + fl_trt, n_af + n_fl)
print()
print('Part 3: pooled AF+flutter endpoint (title treats them as one problem)')
print('  AF only      : recurrence %.2f vs %.2f, p=%.4f' % (af_ctrl / n_af, af_trt / n_af, p_af))
print('  flutter only : recurrence %.2f vs %.2f, p=%.4f' % (fl_ctrl / n_fl, fl_trt / n_fl, p_fl))
print('  pooled       : recurrence %.3f vs %.3f, p=%.4f' % ((af_ctrl + fl_ctrl) / 400, (af_trt + fl_trt) / 400, p_pool))
assert p_af > 0.9 and p_pool < 0.01
print('  Pooled result is highly significant although the AF effect is exactly zero.')

print()
print('CONCLUSION: the spec admits contradictory/empty claims, seed-mined null results,')
print('and AF/flutter conflation, with no endpoint or threshold to reject any of them.')
