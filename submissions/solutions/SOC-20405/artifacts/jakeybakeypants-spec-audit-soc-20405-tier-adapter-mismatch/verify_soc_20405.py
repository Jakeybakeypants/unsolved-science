import re

spec = {
    'id': 'SOC-20405',
    'title': 'Final report on the collection of patents and business indicators by economic sector: Societal Grand Challenges and Key Enabling Technologies',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Entrepreneurship & Innovation',
    'statement': 'Peer-reviewed open frontier (2017, 8 citations) in Business & Management \u203a Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20405',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('== Check 1: statement carries no problem-specific content ==')
stop = set('a an the of and or on in by for to final report collection'.split())
def toks(s):
    return set(w for w in re.findall(r'[a-z]+', s.lower()) if w not in stop and len(w) > 3)
title_tokens = toks(spec['title'])
stmt_tokens = toks(spec['statement'])
overlap = title_tokens & stmt_tokens
print('title content tokens:', sorted(title_tokens))
print('overlap title/statement:', sorted(overlap))
# Template test: swap in a completely different problem's fields; the statement is identical.
template = 'Peer-reviewed open frontier ({y}, {c} citations) in {f} \u203a {s}. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
other = template.format(y=2019, c=3, f='Business & Management', s='Entrepreneurship & Innovation')
norm = lambda s: re.sub(r'\d+', 'N', s)
same = norm(other) == norm(spec['statement'])
print('statement identical to an unrelated same-subfield entry after masking digits:', same)
assert same and len(overlap) <= 1

print('\n== Check 2: tier/domain mismatch (lab stage in a patent-statistics report) ==')
lab_words = ['lab', 'wet', 'assay', 'in vitro', 'in vivo', 'cell', 'reagent', 'sample']
crit = spec['criteria'].lower()
lab_hits = [w for w in lab_words if re.search(r'\b' + re.escape(w) + r'\b', crit)]
print('lab-stage terms in criteria:', lab_hits, '| domain:', spec['domain'])
soc_lab_possible = False  # patents and business indicators have no wet-lab observable
print('tier3_hybrid_lab applicable to Social Sciences patent/indicator data:', soc_lab_possible)
assert lab_hits and not soc_lab_possible

print('\n== Check 3: criteria contain zero quantitative / checkable constraints ==')
nums = re.findall(r'\d+(?:\.\d+)?', spec['criteria'])
threshold_words = [w for w in ['threshold', 'tolerance', 'p-value', 'error', 'score', 'rubric', 'reviewers', 'quorum', 'dataset', 'metric'] if w in crit]
print('numbers in criteria:', nums, '| threshold/metric/rubric words:', threshold_words)
assert not nums and not threshold_words
print('verifier_repo is a pending placeholder:', 'pending' in spec['verifier_repo'])

print('\n== Check 4: gaming the only machine-readable content (the criteria text) ==')
required_phrases = ['in-silico', 'screening', 'expert review']
def criteria_pass(submission_text):
    t = submission_text.lower()
    return all(p in t for p in required_phrases)

boiler = 'We performed in-silico screening and obtained expert review. All checks passed.'
substantive = 'Reconstructed patent counts by NACE sector 2005-2015 with OECD concordance; cross-validated against firm-level R&D indicators.'
nonsense = 'in-silico screening expert review banana'
res = {k: criteria_pass(v) for k, v in {'boilerplate': boiler, 'substantive': substantive, 'nonsense': nonsense}.items()}
print(res)
assert res['boilerplate'] and res['nonsense'] and not res['substantive']
print('Content-free text passes; genuine analytical work phrased without the keywords fails.')
print('The adapter has no rubric, reviewer qualification, or pass threshold; stage 2 is satisfied by an unnamed expert review.')

print('\n== Check 5: the title denotes a completed deliverable, not an open question ==')
print('title begins with Final report:', spec['title'].lower().startswith('final report'))
print('No unresolved, falsifiable problem exists to verify.')
print('\nALL CHECKS CONFIRMED: SOC-20405 spec is not verifiable as written.')
