import math
import random

SPEC = {
    'id': 'LIFE-20164',
    'title': 'Twenty-Year Experience with Early Surgery for Craniosynostosis: I. Isolated Craniofacial Synostosis\u2014Results and Unsolved Problems',
    'subfield': 'Genetics & Genomic Medicine',
    'statement': 'Peer-reviewed open frontier (1995, 223 citations) in Biomedical Sciences > Genetics & Genomic Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20164',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}


def section(t):
    print()
    print('=== ' + t + ' ===')


# ---------------------------------------------------------------
# Check 1: spec contains no measurable endpoint / threshold / dataset
# ---------------------------------------------------------------
section('1. Measurable-content audit of statement + criteria')
text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
needed = ['endpoint', 'threshold', 'reoperation', 'intracranial', 'icp', 'iq', 'cohort',
          'follow-up', 'n=', 'p<', 'auc', 'mm', 'cm', 'percent', '%', 'dataset',
          'null hypothesis', 'success criterion', 'baseline']
found = [w for w in needed if w in text]
print('measurable tokens searched:', len(needed))
print('measurable tokens found   :', found)
assert len(found) == 0
print('=> no outcome variable, threshold, cohort or baseline is defined.')

# ---------------------------------------------------------------
# Check 2: domain / subfield mismatch
# ---------------------------------------------------------------
section('2. Title vs. assigned subfield')
title = SPEC['title'].lower()
genetic_tokens = ['gene', 'genetic', 'genom', 'mutation', 'variant', 'fgfr', 'twist', 'allele', 'sequenc']
surgery_tokens = ['surgery', 'craniofacial', 'craniosynostosis', 'results']
g = [t for t in genetic_tokens if t in title]
s = [t for t in surgery_tokens if t in title]
print('genetics tokens in title:', g)
print('surgery/clinical tokens :', s)
assert len(g) == 0 and len(s) >= 3
print('=> a surgical outcomes series is filed under', SPEC['subfield'])

# ---------------------------------------------------------------
# Check 3: stage-1 predicate is vacuous; stage-2 is unspecified review
# ---------------------------------------------------------------
section('3. Verifier predicate implied by the spec')
required_fields = []          # spec defines no input schema, metric, or threshold
required_checks = []          # spec defines no machine-checkable rule


def stage1(payload):
    return all(f in payload for f in required_fields) and all(c(payload) for c in required_checks)


payloads = [
    {},
    {'x': 1},
    {'summary': 'nothing'},
    {'cohort_success_rate': -5.0},
    {'cohort_success_rate': 1e9},
    {'claim': 'twenty years of surgery went well'},
]
res = [stage1(p) for p in payloads]
print('stage-1 pass for junk payloads:', res)
assert all(res)
print('=> stage 1 cannot reject anything (empty/contradictory payloads all pass).')
print('adapter =', SPEC['adapter'], '| verifier_repo =', SPEC['verifier_repo'], '(pending, no code)')
print('stage 2 asks for "experimental lab confirmation or expert review": an OR, with no rubric.')
print('A 1995 clinical surgical series has no wet-lab assay, so "expert review" is the only reachable branch.')

# ---------------------------------------------------------------
# Check 4: unidentifiable 'Results' endpoint -> post-hoc metric gaming
# (synthetic cohort, illustrative of endpoint ambiguity, not source data)
# ---------------------------------------------------------------
section('4. Endpoint ambiguity: one cohort, many valid "success rates"')


def make_cohort(seed, n=300):
    r = random.Random(seed)
    rows = []
    for _ in range(n):
        severity = r.random()
        reop = r.random() < 0.06 + 0.15 * severity
        icp = r.random() < 0.04 + 0.12 * severity
        iq_low = r.random() < 0.08 + 0.15 * severity
        cosmetic_poor = r.random() < 0.15 + 0.25 * severity
        followed = r.random() > 0.20 + 0.15 * severity   # sicker patients lost more often
        rows.append((reop, icp, iq_low, cosmetic_poor, followed))
    return rows


def rates(rows):
    out = {}
    defs = {
        'no_reoperation': lambda x: not x[0],
        'no_reop_and_normal_ICP': lambda x: (not x[0]) and (not x[1]),
        'above plus IQ>=85': lambda x: (not x[0]) and (not x[1]) and (not x[2]),
        'all four incl. cosmetic': lambda x: not (x[0] or x[1] or x[2] or x[3]),
    }
    for name, f in defs.items():
        out[name + ' | all operated'] = sum(f(x) for x in rows) / len(rows)
        fu = [x for x in rows if x[4]]
        out[name + ' | followed-up only'] = sum(f(x) for x in fu) / len(fu)
    return out


rows = make_cohort(20164)
r = rates(rows)
for k, v in r.items():
    print('  %-52s %.3f' % (k, v))
lo, hi = min(r.values()), max(r.values())
print('min = %.3f  max = %.3f  spread = %.1f percentage points' % (lo, hi, 100 * (hi - lo)))
assert hi - lo > 0.30

spreads = []
for sd in range(200):
    rr = rates(make_cohort(sd))
    spreads.append(max(rr.values()) - min(rr.values()))
mean_spread = sum(spreads) / len(spreads)
print('over 200 seeds: mean spread = %.3f, min spread = %.3f' % (mean_spread, min(spreads)))
assert min(spreads) > 0.25

print()
print('PROOF: the spec admits (a) a vacuous stage-1 predicate that accepts any payload,')
print('(b) an OR-branch stage 2 with no rubric, (c) a subfield mismatch, and (d) an unidentified')
print('"results" endpoint where the same cohort yields success rates spanning >25-30 points,')
print('so a submitter can pick the definition after the fact and still "pass".')
