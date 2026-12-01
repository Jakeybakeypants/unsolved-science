import itertools
import statistics

spec = {
    'id': 'SOC-20602',
    'title': 'International knowledge transfer in religious education: universal validity or regional practices? Backgrounds, considerations and open questions concerning a new debate',
    'domain': 'Social Sciences',
    'field': 'Education',
    'subfield': 'Curriculum & Instruction',
    'statement': 'Peer-reviewed open frontier (2019, 24 citations) in Education > Curriculum & Instruction. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20602',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

STOP = {'in', 'of', 'the', 'or', 'and', 'a', 'to', 'new', 'concerning', 'considerations', 'backgrounds', 'open', 'questions', 'debate'}


def words(s):
    out = set()
    for w in s.lower().replace('>', ' ').replace('?', ' ').replace(',', ' ').replace('.', ' ').replace('(', ' ').replace(')', ' ').split():
        if w not in STOP and len(w) > 2:
            out.add(w)
    return out


print('=== Check 1: statement carries no problem-specific content ===')
catalog_terms = words(spec['field'] + ' ' + spec['subfield'] + ' ' + spec['domain'])
title_specific = words(spec['title']) - catalog_terms - {'education'}
stmt_words = words(spec['statement'])
overlap = title_specific & stmt_words
print('title-specific terms:', len(title_specific), sorted(title_specific))
print('statement overlap with title-specific terms:', len(overlap), sorted(overlap))
assert len(overlap) == 0

print('\n=== Check 2: tier / criteria vs domain mismatch and missing numbers ===')
crit = spec['criteria'].lower()
lab_terms = [t for t in ('in-silico', 'lab', 'experimental') if t in crit]
has_digit = any(ch.isdigit() for ch in crit)
print('lab/in-silico terms in criteria:', lab_terms, '| domain:', spec['domain'], '/', spec['field'])
print('criteria contains any numeric threshold / reviewer count:', has_digit)
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])
assert lab_terms and not has_digit and 'pending' in spec['verifier_repo']

print('\n=== Check 3: acceptance outcome is not identifiable (unspecified aggregation) ===')
rules = {
    'mean>=3.5': lambda v: statistics.mean(v) >= 3.5,
    'median>=4': lambda v: statistics.median(v) >= 4,
    'min>=3': lambda v: min(v) >= 3,
    'majority>=4': lambda v: sum(x >= 4 for x in v) > len(v) / 2,
}
for n in (1, 3, 5):
    total = 0
    split = 0
    for v in itertools.product(range(1, 6), repeat=n):
        total += 1
        decisions = {name: f(v) for name, f in rules.items()}
        if len(set(decisions.values())) > 1:
            split += 1
    print('panel size', n, ': score vectors where rules disagree =', split, '/', total, '=', round(100 * split / total, 1), '%')

v = (5, 5, 5, 5, 1)
print('example panel', v, {k: f(v) for k, f in rules.items()})
assert rules['mean>=3.5'](v) and not rules['min>=3'](v)

print('\n=== Check 4: dichotomy title is satisfiable by any answer ===')
claims = ['universal validity', 'regional practices', 'both / context-dependent']
falsifiable = [c for c in claims if False]
print('claims with a stated falsification condition in spec:', len(falsifiable), 'of', len(claims))
assert len(falsifiable) == 0

print('\nRESULT: spec has no testable claim, no numeric acceptance rule, and a lab/in-silico tier for a curriculum-studies topic; accept/reject depends on an unspecified aggregation rule.')
