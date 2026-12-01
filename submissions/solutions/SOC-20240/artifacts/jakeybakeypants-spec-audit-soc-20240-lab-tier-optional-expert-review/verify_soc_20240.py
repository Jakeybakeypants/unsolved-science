import math
import re

spec = {
    'title': 'Negotiating Meaning Systems in Multi-stakeholder Partnerships Addressing Grand Challenges: Homelessness in Western Canada',
    'domain': 'Social Sciences',
    'statement': 'Peer-reviewed open frontier (2022, 50 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20240',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

STOP = {'in', 'for', 'the', 'a', 'of', 'or', 'and', 'to', 'on'}


def toks(s):
    return {t for t in re.findall(r'[a-z]+', s.lower()) if t not in STOP}


print('=== Check 1: statement contains no problem-specific content ===')
ov = toks(spec['title']) & toks(spec['statement'])
print('title tokens:', len(toks(spec['title'])), 'statement tokens:', len(toks(spec['statement'])))
print('content-word overlap between title and statement:', sorted(ov))
assert len(ov) == 0
print('=> statement is a generic template; it never states a question, variable, or target')

print('\n=== Check 2: criteria contain no quantitative acceptance threshold ===')
nums = re.findall(r'\d+(?:\.\d+)?', spec['criteria'])
print('numeric thresholds in criteria:', nums)
metric_words = {'accuracy', 'error', 'p-value', 'threshold', 'score', 'rubric', 'kappa', 'agreement', 'dataset', 'metric'}
found = metric_words & toks(spec['criteria'])
print('metric/rubric/dataset words in criteria:', sorted(found))
assert not nums and not found

print('\n=== Check 3: lab stage is optional because of the "or" ===')
stage2 = spec['criteria'].split('followed by')[1].strip(' .')
alts = [a.strip() for a in stage2.split(' or ')]
print('stage-2 alternatives:', alts)
lab_required = all('lab' in a for a in alts)
print('lab confirmation required by every alternative?', lab_required)
assert not lab_required
print('tier name says lab:', 'lab' in spec['tier'], '| domain:', spec['domain'], '(a qualitative case-study paper; no assay or lab exists)')
print('=> tier3_hybrid_lab is mismatched; a submission passes stage 2 via "expert review" alone')

print('\n=== Check 4: unrubriced expert review is gameable by reviewer shopping ===')
print('verifier_repo is still pending:', spec['verifier_repo'])
print('Model: a fixed weak submission has per-reviewer acceptance probability p;')
print('the spec fixes neither reviewer count, selection, nor rubric, so a submitter may retry with fresh reviewers.')
print('P(at least one accept in k tries) = 1-(1-p)^k')
for p in (0.05, 0.10, 0.20):
    row = []
    for k in (1, 3, 5, 10, 20):
        row.append('k=%d: %.3f' % (k, 1 - (1 - p) ** k))
    print('p=%.2f ->' % p, ' | '.join(row))
assert abs((1 - 0.9 ** 10) - 0.6513215599) < 1e-9
print('Even with p=0.10 per reviewer, 10 tries give a 65.1% chance of an accept.')

print('\n=== Check 5: in-silico stage is unidentifiable ===')
print('Stage 1 requires "reproducible in-silico / analytical screening", but the spec names no data, model, estimand or reproducibility tolerance.')
print('The source is a qualitative case study (Journal of Business Ethics, 2022), so no canonical computation exists.')

print('\nRESULT: spec admits a vacuous pass (any narrative plus one lenient expert) and cannot distinguish real from fake progress.')
