import math

spec = {
    'id': 'SOC-20420',
    'title': 'Grand challenges in interdisciplinary physics',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': 'Peer-reviewed open frontier (2014, 7 citations) in Business & Management \u203a Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20420',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'source_doi': '10.3389/fphy.2014.00058',
}

STOP = {'in', 'and', 'of', 'the', 'a', 'to', 'or', 'for', 'on'}


def toks(s):
    out = set()
    for w in s.lower().replace('/', ' ').replace('-', ' ').split():
        w = ''.join(ch for ch in w if ch.isalpha())
        if w and w not in STOP:
            out.add(w)
    return out


print('=== Check 1: title/source vs catalog taxonomy ===')
journal_code = spec['source_doi'].split('/')[1].split('.')[0]
print('DOI journal code:', journal_code, '(Frontiers in Physics)')
title_t = toks(spec['title'])
tax_t = toks(spec['domain'] + ' ' + spec['field'] + ' ' + spec['subfield'])
overlap = title_t & tax_t
print('title tokens   :', sorted(title_t))
print('taxonomy tokens:', sorted(tax_t))
print('lexical overlap:', sorted(overlap), '-> size', len(overlap))
assert journal_code == 'fphy' and len(overlap) == 0
assert 'physics' not in toks(spec['statement'])
print('Physics source is filed under Social Sciences / Org. Behavior; statement never mentions physics.')

print('\n=== Check 2: statement is a pure template carrying no problem content ===')
st = spec['statement']
sub = spec['field'] + ' \u203a ' + spec['subfield']
template = st.replace(sub, '<FIELD>')
print('template:', template)
print('title words appearing in statement:', sorted(title_t & toks(st)))
assert len(title_t & toks(st)) == 0
assert sub in st
print('Statement is determined by (year, citations, field) only; the title and the challenge are not encoded.')

print('\n=== Check 3: criteria have no pass predicate ===')
crit = spec['criteria']
num_tokens = [w for w in crit.split() if any(c.isdigit() for c in w)]
measurable = ['threshold', 'tolerance', 'p<', 'alpha', 'score', 'metric', 'quorum', 'reviewers', 'effect size', 'sample']
found = [m for m in measurable if m in crit.lower()]
print('numeric tokens in criteria:', num_tokens)
print('measurable/acceptance terms:', found)
print('Stage 2 is the disjunction "lab confirmation OR expert review":', ' or ' in crit)
assert len(num_tokens) == 0 and len(found) == 0
print('Tier3 "hybrid_lab" demands an experiment, but "or expert review" lets opinion substitute for it.')
print('verifier_repo:', spec['verifier_repo'], '-> pending:', 'pending' in spec['verifier_repo'])
assert 'pending' in spec['verifier_repo']

print('\n=== Check 4: acceptance outcome is unidentifiable (quorum unspecified) ===')


def accept_prob(n, q, p):
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(q, n + 1))


n = 5
p_junk = 0.30  # probability a reviewer waves through a vacuous submission
probs = {q: accept_prob(n, q, p_junk) for q in range(1, n + 1)}
for q, v in probs.items():
    print('  n=5 reviewers, quorum=%d -> P(vacuous submission passes) = %.5f' % (q, v))
spread = probs[1] / probs[5]
print('spread between loosest and strictest legal reading: %.1fx' % spread)
assert probs[1] > 0.8 and probs[5] < 0.01 and spread > 100

# Stage 1 gaming: in-silico screening has no defined observable, so any
# self-reported number is admissible (compute_runs_on = contributor_local).
vacuous_stage1 = {'claim': 'organizational behavior exhibits physics-like phase transitions', 'metric': None}
required_fields = []  # the spec names none
missing = [f for f in required_fields if f not in vacuous_stage1]
print('\nVacuous Stage-1 payload accepted by schema-less spec:', len(missing) == 0)
assert len(missing) == 0

print('\nRESULT: title/domain mismatch, template statement, no acceptance predicate,')
print('unspecified quorum (>100x pass-rate swing), and pending verifier => spec is gameable.')
