import math
from itertools import product

# SOC-20422 spec audit repro. Standard library only (no numpy), deterministic, fast.
# Shows: (1) the literal criteria gate accepts contradictory claims with no lab data;
# (2) the unspecified operationalisation lets one fixed corpus give both verdicts;
# (3) the unspecified reliability metric lets raw agreement pass while kappa is poor.


def stage1_reproducible(fn):
    # 'reproducible in-silico / analytical screening' modelled literally: same output twice
    return fn() == fn()


def stage2_confirmed(lab_data, expert_signoff):
    # 'experimental lab confirmation OR expert review'
    return bool(lab_data) or bool(expert_signoff)


def accepted(fn, lab_data, expert_signoff):
    return stage1_reproducible(fn) and stage2_confirmed(lab_data, expert_signoff)


print('=== Part 1: literal criteria gate accepts contradictory, data-free claims ===')
claim_a = lambda: 'Gates Grand Challenges coverage was predominantly positive'
claim_b = lambda: 'Gates Grand Challenges coverage was NOT predominantly positive'
ok_a = accepted(claim_a, lab_data=None, expert_signoff=True)
ok_b = accepted(claim_b, lab_data=None, expert_signoff=True)
print('claim A accepted:', ok_a)
print('claim B (negation of A) accepted:', ok_b)
assert ok_a and ok_b
print('Hard-coded constants pass stage 1 (trivially reproducible); no wet lab exists for a media study,')
print('so stage 2 collapses to an unspecified expert sign-off. No corpus, coding scheme, or threshold is defined.')

print()
print('=== Part 2: one fixed corpus, 8 plausible operationalisations, opposite verdicts ===')
arts = []
for o in range(10):          # 10 small outlets, circulation weight 1
    for i in range(20):
        h = 1 if i < 16 else (0 if i < 18 else -1)
        b = 1 if i < 14 else (0 if i < 17 else -1)
        arts.append({'circ': 1, 'h': h, 'b': b})
for o in range(5):           # 5 large outlets, circulation weight 50
    for i in range(20):
        h = 1 if i < 6 else (0 if i < 12 else -1)
        b = 1 if i < 4 else (0 if i < 10 else -1)
        arts.append({'circ': 50, 'h': h, 'b': b})


def share_positive(unit, weighting, neutral):
    w = (lambda a: 1) if weighting == 'article_count' else (lambda a: a['circ'])
    num = sum(w(a) for a in arts if a[unit] == 1)
    if neutral == 'neutral_in_denominator':
        den = sum(w(a) for a in arts)
    else:
        den = sum(w(a) for a in arts if a[unit] != 0)
    return num / den


verdicts = []
for unit, weighting, neutral in product(['h', 'b'], ['article_count', 'circulation'],
                                        ['neutral_in_denominator', 'neutral_excluded']):
    s = share_positive(unit, weighting, neutral)
    v = s > 0.5
    verdicts.append(v)
    print('unit=%s weighting=%-13s %-22s positive_share=%.3f -> predominantly_positive=%s' % (unit, weighting, neutral, s, v))
assert any(verdicts) and not all(verdicts)
print('Verdicts True: %d, False: %d, on the SAME corpus.' % (sum(verdicts), len(verdicts) - sum(verdicts)))

print()
print('=== Part 3: unspecified reliability metric (percent agreement vs Cohen kappa) ===')
n = 1000
both_neutral, a_neu_b_pos, a_pos_b_neu, both_pos = 940, 25, 25, 10
assert both_neutral + a_neu_b_pos + a_pos_b_neu + both_pos == n
po = (both_neutral + both_pos) / n
pa = (a_pos_b_neu + both_pos) / n
pb = (a_neu_b_pos + both_pos) / n
pe = pa * pb + (1 - pa) * (1 - pb)
kappa = (po - pe) / (1 - pe)
print('raw agreement = %.3f (looks excellent)' % po)
print('Cohen kappa    = %.3f (poor/fair)' % kappa)
assert po >= 0.95 and kappa < 0.4
print('Without a named statistic and threshold, the same coder data passes or fails by choice of metric.')

print()
print('RESULT: criteria are a generic template and do not identify an observable, corpus, coding scheme, reliability metric, or acceptance rule.')
