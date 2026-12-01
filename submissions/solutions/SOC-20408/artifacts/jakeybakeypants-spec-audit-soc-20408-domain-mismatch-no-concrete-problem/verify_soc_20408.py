import math

spec = {
    'id': 'SOC-20408',
    'title': 'Workshop on the Implementation of the Grand Challenges',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': 'Peer-reviewed open frontier (2010, 8 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'doi': '10.1093/icb/icq138',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20408',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# 1. DOI prefix check: 10.1093/icb/* is the Oxford University Press code for the journal
# Integrative and Comparative Biology (a biology journal), not a management journal.
prefix = spec['doi'].split('/')[1]
journal_codes = {'icb': 'Integrative and Comparative Biology (organismal biology)'}
print('DOI journal code:', prefix, '->', journal_codes.get(prefix, 'unknown'))
bio_journal = prefix in journal_codes
print('Source journal is biology while catalog says domain =', spec['domain'], ':', bio_journal)

# 2. Statement contains no problem-specific content: no title token appears in it.
def toks(s):
    out = []
    for w in s.lower().replace('>', ' ').replace(',', ' ').replace('.', ' ').split():
        if len(w) > 3:
            out.append(w)
    return set(out)

stop = {'with', 'that', 'this', 'from', 'into', 'of', 'the', 'and'}
title_t = toks(spec['title']) - stop
stmt_t = toks(spec['statement'])
overlap = title_t & stmt_t
print('Title tokens:', sorted(title_t))
print('Title tokens present in statement:', sorted(overlap))
print('Title/statement Jaccard overlap:', round(len(overlap) / len(title_t | stmt_t), 4))

# 3. Statement has no quantity, objective, or acceptance condition.
markers = ['minimi', 'maximi', 'prove', 'bound', 'determine', 'estimate', 'threshold', 'error', 'compute', 'show that']
found = [m for m in markers if m in spec['statement'].lower()]
print('Objective/acceptance markers found:', found)

# 4. Tier/verifier mismatch.
pending = 'pending' in spec['verifier_repo']
lab_required = 'lab confirmation' in spec['criteria']
insilico_required = 'in-silico' in spec['criteria']
print('verifier_repo is placeholder (pending):', pending)
print('criteria demand in-silico AND lab stages:', insilico_required and lab_required)
print('adapter is human peer review (no machine-checkable stage):', spec['adapter'] == 'protocol_peer_review')

# 5. Any payload is vacuously acceptable: with no schema, no metric, and no verifier,
# every candidate (including an empty one) gets the same pass/fail outcome.
def accepts(payload):
    # The only machine-checkable content in the spec: nothing constrains the payload.
    return True

candidates = [{}, {'x': 1}, {'claim': 'anything'}, {'value': math.pi}]
print('Candidates accepted by spec constraints:', sum(accepts(c) for c in candidates), 'of', len(candidates))

assert bio_journal and not overlap and not found and pending
print('PROOF: domain/field mismatch, no concrete problem, and unverifiable placeholder verifier confirmed.')
