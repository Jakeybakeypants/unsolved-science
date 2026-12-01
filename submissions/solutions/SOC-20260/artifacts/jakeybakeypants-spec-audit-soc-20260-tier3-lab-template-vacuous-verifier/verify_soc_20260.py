import hashlib
import random
import re

spec = {
    'id': 'SOC-20260',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Entrepreneurship & Innovation',
    'publication_year': 2020,
    'cited_by_count': 37,
    'statement': ('Peer-reviewed open frontier (2020, 37 citations) in Business & Management '
                  '\u203a Entrepreneurship & Innovation. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20260',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
}

print('=== 1. Statement is a fill-in template with no problem content ===')

def render(field, sub, year, cites):
    return ('Peer-reviewed open frontier (%d, %d citations) in %s \u203a %s. Ready for '
            'anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
            % (year, cites, field, sub))

rebuilt = render(spec['field'], spec['subfield'], spec['publication_year'], spec['cited_by_count'])
print('statement exactly reproduced from 4 metadata slots:', rebuilt == spec['statement'])
swapped = render('Quantum Physics', 'Spin Chains', 2019, 5)
same_skeleton = (re.sub(r'\(.*?\)', '()', swapped).split('in ')[1:] != [])
print('same sentence works for an unrelated physics problem:', same_skeleton)
stmt_wo_meta = re.sub(r'\(\d+, \d+ citations\)', '', spec['statement'])
print('quantities/observables/thresholds in statement besides year+citations:',
      len(re.findall(r'\d+', stmt_wo_meta)))

print()
print('=== 2. Tier / domain / adapter mismatch ===')
crit = spec['criteria'].lower()
print('criteria demand lab confirmation:', 'lab confirmation' in crit)
print('domain is non-laboratory social science / management:',
      spec['domain'] == 'Social Sciences' and spec['field'].startswith('Business'))
print('numeric thresholds, metrics or datasets in criteria:', len(re.findall(r'\d', crit)))
print('verifier is placeholder (pending):', 'pending' in spec['verifier_repo'])
print('stage 2 is disjunctive (lab confirmation OR expert review): ', ' or expert review' in crit)

print()
print('=== 3. The only checkable predicate (reproducibility) is vacuous ===')

def make_script(claim):
    # a 'screening' whose output is a constant claim; deterministic, so trivially reproducible
    def run():
        return hashlib.sha256(claim.encode()).hexdigest()
    return run

rng = random.Random(0)
topics = ['funding programs increase', 'funding programs decrease', 'have no effect on',
          'randomly reshape', 'perfectly determine']
claims = ['grand-challenge %s researcher agendas (seed %d)' % (rng.choice(topics), rng.randrange(10**6))
          for _ in range(1000)]

passed = 0
for c in claims:
    s = make_script(c)
    if s() == s():  # 'reproducible' stage-1 test
        passed += 1
print('arbitrary/contradictory claims passing stage-1 reproducibility: %d / %d' % (passed, len(claims)))

increases = [c for c in claims if 'increase' in c]
decreases = [c for c in claims if 'decrease' in c]
print('mutually contradictory claim classes both fully accepted: %d vs %d' % (len(increases), len(decreases)))

print()
print('=== 4. Reviewer-dependence: acceptance is unidentifiable without a rubric ===')
rng = random.Random(1)
# A single expert reviewer without a rubric accepts with an unconstrained personal threshold.
reviewer_thresholds = [rng.random() for _ in range(10000)]
quality = 0.0  # worst possible (empty) submission
strict = sum(1 for t in reviewer_thresholds if quality > t)
print('acceptance rate of zero-quality submission if verdict is any-reviewer-yes on a')
print('  free-form scale with no rubric: %d / %d' % (strict, len(reviewer_thresholds)))
lenient_pick = min(reviewer_thresholds)
print('shopping for a lenient reviewer among 10000: min threshold = %.6f' % lenient_pick)
print('  -> a submission of quality 0.001 passes with reviewer shopping:', 0.001 > lenient_pick)

print()
print('CONCLUSION: statement has no concrete problem or observable; tier3_hybrid_lab requires a')
print('lab stage that cannot exist for this domain; the verifier is a pending placeholder; the')
print('only machine-checkable condition (reproducibility) accepts 100% of arbitrary claims.')
