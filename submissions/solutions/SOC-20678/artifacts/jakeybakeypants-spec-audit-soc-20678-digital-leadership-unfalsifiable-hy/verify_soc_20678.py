import json
import hashlib
import random
import re

SPEC = {
    'id': 'SOC-20678',
    'title': 'Open Questions and Tensions in Digital Leadership Research: Why it is time to rethink leadership again',
    'domain': 'Social Sciences',
    'statement': 'Peer-reviewed open frontier (2023, 3 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20678',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

STOP = set('of the in and or to a an it is why time again open peer reviewed frontier ready for'.split())


def words(s):
    return [w for w in re.findall(r'[a-z]+', s.lower()) if w not in STOP and len(w) > 3]


print('=== Check 1: topic content of statement+criteria vs title ===')
title_w = set(words(SPEC['title']))
spec_w = set(words(SPEC['statement'] + ' ' + SPEC['criteria'] + ' ' + SPEC['adapter']))
overlap = sorted(title_w & spec_w)
print('title content words :', sorted(title_w))
print('overlap with spec text:', overlap)
for w in ['digital', 'leadership', 'tensions', 'questions', 'rethink']:
    assert w not in spec_w
print('digital/leadership/tensions/questions/rethink all absent from statement+criteria')

print('\n=== Check 2: quantitative content of criteria ===')
digits = re.findall(r'\d', SPEC['criteria'])
print('digits in criteria:', len(digits), '(no threshold, metric, effect size, sample size, or hypothesis)')
assert len(digits) == 0

print('\n=== Check 3: verifier is pending / lab stage irrelevant ===')
print('verifier_repo =', SPEC['verifier_repo'], '-> pending:', 'pending' in SPEC['verifier_repo'])
print('domain =', SPEC['domain'], '| tier =', SPEC['tier'], '(hybrid_lab, but source is a conceptual review)')

print('\n=== Check 4: literal reading of criteria is problem-independent and non-discriminating ===')
# Literal reading: stage1 = reproducible (same output twice) AND
# stage2 = (lab_confirmed OR expert_review_signed), both self-asserted fields.


def literal_verifier(payload, runner):
    out1 = runner()
    out2 = runner()
    stage1 = hashlib.sha256(out1.encode()).hexdigest() == hashlib.sha256(out2.encode()).hexdigest()
    stage2 = bool(payload.get('lab_confirmed')) or bool(payload.get('expert_review_signed'))
    return stage1 and stage2


def make_runner(text, seed=0):
    def run():
        rnd = random.Random(seed)  # fixed seed: trivially 'reproducible'
        return text + str(rnd.random())
    return run


claim_a = 'Digital leadership is fundamentally different from traditional leadership.'
claim_not_a = 'Digital leadership is NOT different from traditional leadership.'
unrelated = 'The sum of 2+2 is 5 and this concerns zeolite catalysts.'
payload = {'expert_review_signed': True, 'lab_confirmed': False}
res = {}
for name, text in [('claim_A', claim_a), ('claim_not_A', claim_not_a), ('unrelated_nonsense', unrelated)]:
    res[name] = literal_verifier(payload, make_runner(text))
    print(f'{name:20s} -> accepted = {res[name]}')
assert all(res.values())

# Problem-independence: the verifier takes no input from SPEC at all.
print('verifier signature uses no field of SPEC (title, subfield, DOI): accepted regardless of problem')

# Without the self-asserted flag, even a correct claim fails; the flag, not the science, decides.
print('no flag, claim_A     -> accepted =', literal_verifier({}, make_runner(claim_a)))

print('\nRESULT: a claim and its negation, plus nonsense, are all accepted by the literal criteria;')
print('acceptance depends only on a self-asserted boolean, so the spec admits no falsifiable test.')
print(json.dumps({'overlap_topic_words': len(overlap), 'digits_in_criteria': len(digits), 'accepted': res}))
