import math
import json
import hashlib

SPEC = {
    'title': 'New modes of managing grand challenges: Cross-sector collaboration and the refugee crisis of the Asia Pacific',
    'field': 'Political Science',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20272',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# ---------------------------------------------------------------
# Part A: the criteria contain no quantitative or checkable content
# ---------------------------------------------------------------
crit = SPEC['criteria']
print('Criteria contains any digit/threshold:', any(ch.isdigit() for ch in crit))
for word in ['threshold', 'dataset', 'seed', 'rubric', 'quorum', 'reviewers', 'metric', 'conflict']:
    print('  mentions %-10s: %s' % (word, word in crit.lower()))
assert not any(ch.isdigit() for ch in crit)
assert 'lab confirmation or expert review' in crit  # disjunction: lab branch optional


def vacuous_screen(claim):
    # 'Reproducible in-silico / analytical screening' as literally specified:
    # any deterministic program qualifies. This one ignores its input entirely.
    return {'status': 'pass', 'score': 1.0}


def reproducible(fn, claim):
    h1 = hashlib.sha256(json.dumps(fn(claim), sort_keys=True).encode()).hexdigest()
    h2 = hashlib.sha256(json.dumps(fn(claim), sort_keys=True).encode()).hexdigest()
    return h1 == h2, h1


claim_a = 'Cross-sector collaboration improves refugee-response outcomes in the Asia Pacific.'
claim_b = 'NOT: ' + claim_a  # directly contradictory claim
claim_c = 'asdf qwerty nonsense'  # garbage
results = {}
for name, c in [('claim_A', claim_a), ('claim_not_A', claim_b), ('garbage', claim_c)]:
    ok, h = reproducible(vacuous_screen, c)
    results[name] = (ok, h)
    print('Stage 1 %-12s reproducible=%s pass=%s hash=%s' % (name, ok, vacuous_screen(c)['status'] == 'pass', h[:12]))
assert all(v[0] for v in results.values())
assert len(set(v[1] for v in results.values())) == 1  # indistinguishable outputs
print('Stage 1 passes a claim, its negation and garbage identically.')

# ---------------------------------------------------------------
# Part B: stage 2 (expert review) has unspecified panel size k and
# acceptance threshold t, so the acceptance rate of a WORTHLESS
# submission spans nearly [0,1] across spec-admissible choices.
# ---------------------------------------------------------------
p_false = 0.20  # chance a single reviewer wrongly accepts a null submission


def accept_prob(k, t, p):
    return sum(math.comb(k, i) * p ** i * (1 - p) ** (k - i) for i in range(t, k + 1))


rates = {}
for k in range(1, 16):
    for t in range(1, k + 1):
        rates[(k, t)] = accept_prob(k, t, p_false)

lo_key = min(rates, key=rates.get)
hi_key = max(rates, key=rates.get)
print('Spec-admissible (k,t) cells: %d' % len(rates))
print('Min false-accept rate: %.3e at (k,t)=%s' % (rates[lo_key], lo_key))
print('Max false-accept rate: %.3f at (k,t)=%s' % (rates[hi_key], hi_key))
print('Modest panel (3,2): %.3f; any-one-of-15: %.3f' % (rates[(3, 2)], rates[(15, 1)]))
assert min(rates.values()) < 0.01
assert max(rates.values()) > 0.95

# Reviewer shopping: submitter picks panel composition (no COI rule in spec)
friendly_p = 0.9
print('Panel of 3 friendly reviewers, majority rule: accept prob for null = %.3f' % accept_prob(3, 2, friendly_p))
assert accept_prob(3, 2, friendly_p) > 0.9

# ---------------------------------------------------------------
# Part C: tier/verifier mismatch. A lab-tier route is meaningless for a
# political-science policy paper, so the stage-2 disjunction collapses to
# unstructured 'expert review'; the verifier repo is only a pending stub.
# ---------------------------------------------------------------
lab_possible = False  # no wet/physical lab exists for this subject matter
review_ok = True  # satisfiable by any single endorsement as specified
stage2 = lab_possible or review_ok
print('Stage 2 satisfied with lab_possible=%s: %s' % (lab_possible, stage2))
assert stage2
assert 'pending' in SPEC['verifier_repo']
print('RESULT: verification is vacuous; acceptance is set by unspecified panel size and threshold (%.1e to %.3f), not by scientific content.' % (min(rates.values()), max(rates.values())))
