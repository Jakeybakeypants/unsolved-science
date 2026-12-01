import json

SPEC = {
    'id': 'SOC-20126',
    'title': 'Open problem as a tool in the work of subject teachers',
    'domain': 'Social Sciences',
    'field': 'Education',
    'subfield': 'Curriculum & Instruction',
    'statement': 'Peer-reviewed open frontier (2012, 0 citations) in Education > Curriculum & Instruction. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20126',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'bounty_usd': 0,
    'cited_by': 0,
    'year': 2012,
}

STOP = {'as', 'a', 'in', 'the', 'of', 'to', 'and', 'for', 'or'}


def words(text):
    out = set()
    for w in text.lower().split():
        w = ''.join(ch for ch in w if ch.isalnum())
        if w and w not in STOP:
            out.add(w)
    return out


# 1. Tier/domain mismatch: wet-lab / in-silico stage demanded for a pedagogy topic.
lab_terms = ['in-silico', 'experimental lab', 'screening']
hits = [t for t in lab_terms if t in SPEC['criteria'].lower()]
print('lab/in-silico terms required by criteria:', hits)
print('domain/field:', SPEC['domain'], '/', SPEC['field'])
assert len(hits) == 3
assert SPEC['field'] == 'Education'

# 2. Criteria are an unfalsifiable OR: stage 2 accepts 'expert review' as an alternative.
crit = SPEC['criteria'].lower()
has_or = ' or expert review' in crit
numeric_tokens = [w for w in crit.split() if any(c.isdigit() for c in w)]
print('stage 2 satisfiable by expert review alone:', has_or)
print('numeric thresholds / metrics in criteria:', len(numeric_tokens))
assert has_or and len(numeric_tokens) == 0

# 3. Statement does not carry the title's content: no concrete problem formulated.
title_w = words(SPEC['title'])
stmt_w = words(SPEC['statement'])
missing = sorted(title_w - stmt_w)
print('title content words:', sorted(title_w))
print('title words absent from statement:', missing, len(missing), 'of', len(title_w))
assert len(missing) >= 4

# 4. Verifier is a pending stub, so nothing machine-checks any submission.
stub = 'pending' in SPEC['verifier_repo']
print('verifier_repo is pending stub:', stub)
assert stub


def toy_verdict(payload):
    # Models the catalog: protocol_peer_review has no executable checker
    # (pending stub), so the verdict cannot depend on payload content.
    if stub:
        return 'undetermined'
    return 'accepted' if payload else 'rejected'


good = {'claim': 'quantified effect of open tasks on student outcomes', 'n': 240}
bad = {'claim': 'x'}
empty = {}
verdicts = [toy_verdict(p) for p in (good, bad, empty)]
print('verdicts for rigorous / trivial / empty payload:', verdicts)
assert len(set(verdicts)) == 1

# 5. Concept conflation: 'open problem' here is a pedagogical term (an open-ended
# classroom task), not an unsolved research question, yet the catalog marks it status=open.
print('source year/citations:', SPEC['year'], SPEC['cited_by'], '| bounty USD:', SPEC['bounty_usd'])
pedagogy_markers = ['teacher', 'subject', 'tool']
print('pedagogy markers in title:', [m for m in pedagogy_markers if m in SPEC['title'].lower()])
assert all(m in SPEC['title'].lower() for m in ['teacher', 'subject', 'tool'])

print(json.dumps({'problem': SPEC['id'], 'checks_passed': 5, 'loophole': 'tier3 lab/in-silico mismatch + no concrete problem + unverifiable peer review + pedagogical-term conflation'}))
print('ALL CHECKS PASSED')
