import math
import random

# Pure-stdlib repro (no numpy needed). Runs in about 1-3 seconds.
# Claim: HLTH-20410 fixes no endpoint, comparator, stratum, or effect size, and
# its verifier is a pending peer-review stub. Under a true null (IGV has NO
# effect on anything), an analyst can pick among the unconstrained analysis
# forks and report a nominally significant 'clinical significance of IGV'.

spec = {
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20410',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}
missing = [w for w in ['endpoint', 'outcome', 'bleeding', 'mortality', 'rebleeding', 'comparator',
                       'cohort', 'population', 'hazard', 'confidence', 'multiplicity', 'alpha']
           if w in spec['criteria'].lower()]
print('Spec check: pending verifier =', 'pending' in spec['verifier_repo'])
print('Spec check: clinical/statistical terms present in criteria:', missing)
print('Spec check: criteria demand "experimental lab confirmation" for a retrospective bedside question:',
      'lab confirmation' in spec['criteria'])

ENDPOINTS = {  # true null: same event rate in every group
    'bleeding_1y': 0.20,
    'rebleeding': 0.25,
    'all_cause_death': 0.30,
    'liver_death': 0.20,
    'encephalopathy': 0.25,
}
GROUPS = {'IGV': 60, 'GOV': 100, 'EV': 100, 'NONE': 100}
COMPARATORS = ['GOV', 'EV', 'NONE']
STRATA = ['all', 'AB', 'C']  # Child-Pugh subgroup forks


def pval(e1, n1, e2, n2):
    if n1 < 5 or n2 < 5:
        return None
    p = (e1 + e2) / (n1 + n2)
    if p <= 0 or p >= 1:
        return 1.0
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (e1 / n1 - e2 / n2) / se
    return math.erfc(abs(z) / math.sqrt(2))


def one_sim(rng):
    n = {}
    ev = {}
    for g, size in GROUPS.items():
        for _ in range(size):
            r = rng.random()
            st = 'AB' if r < 0.8 else 'C'
            for key in ('all', st):
                n[(g, key)] = n.get((g, key), 0) + 1
            for e, rate in ENDPOINTS.items():
                if rng.random() < rate:
                    for key in ('all', st):
                        ev[(g, key, e)] = ev.get((g, key, e), 0) + 1
    ps = []
    first = None
    for e in ENDPOINTS:
        for c in COMPARATORS:
            for s in STRATA:
                p = pval(ev.get(('IGV', s, e), 0), n.get(('IGV', s), 0),
                         ev.get((c, s, e), 0), n.get((c, s), 0))
                if p is None:
                    continue
                ps.append(p)
                if first is None:
                    first = p  # one fixed, pre-specified test
    return first, ps


rng = random.Random(20410)
M = 400
single_hit = 0
any_hit = 0
bonf_hit = 0
sig_counts = 0
ntests = 0
for _ in range(M):
    first, ps = one_sim(rng)
    ntests = max(ntests, len(ps))
    if first is not None and first < 0.05:
        single_hit += 1
    if min(ps) < 0.05:
        any_hit += 1
    if min(ps) < 0.05 / len(ps):
        bonf_hit += 1
    sig_counts += sum(1 for p in ps if p < 0.05)

single_rate = single_hit / M
any_rate = any_hit / M
bonf_rate = bonf_hit / M
print('Null simulations (IGV has zero true effect):', M)
print('Analysis forks per dataset (endpoint x comparator x stratum):', ntests)
print('False-positive rate, one pre-specified test: %.3f' % single_rate)
print('False-positive rate, analyst reports best of the forks (p<0.05): %.3f' % any_rate)
print('False-positive rate with Bonferroni over forks: %.3f' % bonf_rate)
print('Mean nominally significant forks per null dataset: %.2f' % (sig_counts / M))

assert 'pending' in spec['verifier_repo']
assert not missing
assert single_rate < 0.12
assert any_rate > 0.35, any_rate
assert any_rate > 4 * single_rate
print('PROOF: with no fixed endpoint, comparator, stratum, or multiplicity rule, a null IGV effect passes a nominal p<0.05 check in %.0f%% of datasets versus about 5%% for a fixed test.' % (100 * any_rate))
