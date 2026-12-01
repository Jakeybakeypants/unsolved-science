import math
import re

spec = {
    'title': 'Interpretive Justice in Organizations: A Preliminary Discussion of Problems and Open Questions',
    'domain': 'Social Sciences',
    'field': 'Law',
    'subfield': 'Comparative Law',
    'statement': 'Peer-reviewed open frontier (2026, 0 citations) in Law > Comparative Law. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20745',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

stop = set('a an the of in and or to for on with by is are be as at from this that'.split())

def toks(s):
    return {w for w in re.findall(r'[a-z]+', s.lower()) if w not in stop and len(w) > 2}

# 1. Spec text carries no problem-specific content
title_t = toks(spec['title'])
spec_t = toks(spec['statement'] + ' ' + spec['criteria'])
shared = title_t & spec_t
print('title-specific tokens:', sorted(title_t))
print('shared with statement+criteria:', sorted(shared))
print('Jaccard overlap = %.3f' % (len(shared) / len(title_t | spec_t)))

# 2. Quantitative acceptance parameters present in criteria
nums = re.findall(r'\d+(?:\.\d+)?', spec['criteria'])
print('numeric thresholds/quorum/rubric values in criteria:', len(nums))

# 3. Tier/domain mismatch: stage 2 'experimental lab' on a legal-theory paper
lab_terms = [w for w in ('lab', 'experimental', 'in-silico') if w in spec['criteria'].lower()]
print('lab/in-silico terms required:', lab_terms, 'for domain', spec['domain'], '/', spec['field'])
print('criteria allow "or expert review" as the sole stage-2 route -> lab stage is vacuous')

# 4. Unspecified quorum => acceptance of an arbitrary (null-quality) submission varies by rule
# Each reviewer approves a null/low-quality submission with p = 0.5 (undefined rubric).
p = 0.5
n = 5
any_one = 1 - (1 - p) ** n
majority = sum(math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(3, n + 1))
unanimous = p ** n
print('P(accept null submission), n=5 reviewers: any-one=%.4f majority=%.4f unanimous=%.4f' % (any_one, majority, unanimous))
print('spread across admissible readings = %.4f' % (any_one - unanimous))

assert len(shared) == 0 or len(shared) / len(title_t) < 0.2
assert len(nums) == 0
assert any_one - unanimous > 0.9
print('PROOF: no concrete problem, no numeric acceptance rule, lab stage inapplicable, outcome rule-dependent.')
