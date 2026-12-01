import json

SPEC = {
    'id': 'SOC-20605',
    'title': 'The role of organizations in the public communication of science - Early research, recent studies, and open questions',
    'field': 'Communication & Media Studies',
    'subfield': 'Mass Communication & Journalism',
    'publication_year': 2022,
    'cited_by_count': 22,
    'statement': 'Peer-reviewed open frontier (2022, 22 citations) in Communication & Media Studies \u203a Mass Communication & Journalism. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20605',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

STOP = set('the of in and a to for on role early recent studies open questions'.split())


def words(s):
    out = []
    cur = ''
    for ch in s.lower():
        if ch.isalpha():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out


# ---- Check 1: statement is pure catalog metadata (template reproduces it exactly)
def template(field, sub, year, cites):
    return ('Peer-reviewed open frontier (%d, %d citations) in %s \u203a %s. Ready for anti-loophole '
            'formalization, benchmarking, or verifiable breakthroughs.' % (year, cites, field, sub))


regen = template(SPEC['field'], SPEC['subfield'], SPEC['publication_year'], SPEC['cited_by_count'])
template_exact = regen == SPEC['statement']
print('1. statement regenerated exactly from metadata only:', template_exact)

# ---- Check 2: title content words that appear in statement+criteria
title_words = sorted(set(w for w in words(SPEC['title']) if w not in STOP and len(w) > 3))
corpus = set(words(SPEC['statement'] + ' ' + SPEC['criteria']))
missing = [w for w in title_words if w not in corpus]
coverage = 1 - len(missing) / len(title_words)
print('2. title content words:', title_words)
print('   absent from statement+criteria:', missing)
print('   topical coverage = %.2f' % coverage)

# ---- Check 3: machine-checkable acceptance predicates in the criteria
crit = SPEC['criteria']
numeric_tokens = [t for t in crit.replace('/', ' ').split() if any(c.isdigit() for c in t)]
has_metric = any(k in crit.lower() for k in ['threshold', 'accuracy', 'error', 'p-value', 'effect size', 'dataset', 'rubric', 'score'])
print('3. numeric thresholds in criteria:', len(numeric_tokens), '| metric/dataset/rubric terms:', has_metric)

# ---- Check 4: mock verifier that implements ONLY what the criteria say
# Stage 1: 'reproducible in-silico/analytical screening' -> any deterministic artifact.
# Stage 2: 'experimental lab confirmation OR expert review' -> any one flag suffices.
def stage1(sub):
    return sub['analysis']() == sub['analysis']()


def stage2(sub):
    return bool(sub.get('lab_confirmation') or sub.get('expert_review'))


def verify(sub):
    return stage1(sub) and stage2(sub)


claim_a = {'claim': 'Organizational PR amplifies public trust in science', 'analysis': lambda: sum(range(10)), 'expert_review': 'self-attested'}
claim_b = {'claim': 'Organizational PR erodes public trust in science', 'analysis': lambda: 42, 'expert_review': 'self-attested'}
claim_c = {'claim': 'Banana', 'analysis': lambda: 0, 'expert_review': 'self-attested'}
res = [verify(c) for c in (claim_a, claim_b, claim_c)]
print('4. contradictory/nonsense claims all pass mock verifier:', res)

# ---- Check 5: tier/domain mismatch + unusable verifier
lab_stage_meaningful = False  # social-science literature review: no assay, cell line, or instrument defined
verifier_pending = 'pending' in SPEC['verifier_repo']
print('5. verifier_repo is placeholder:', verifier_pending, '| lab stage defined for domain:', lab_stage_meaningful)

assert template_exact
assert coverage < 0.5
assert len(numeric_tokens) == 0 and not has_metric
assert all(res) and claim_a['claim'] != claim_b['claim']
assert verifier_pending
print(json.dumps({'template_exact': template_exact, 'topical_coverage': round(coverage, 2),
                  'acceptance_numbers': len(numeric_tokens), 'contradictory_claims_accepted': sum(res)}))
print('RESULT: spec carries no problem-specific content and no falsifiable acceptance test; any claim passes.')
