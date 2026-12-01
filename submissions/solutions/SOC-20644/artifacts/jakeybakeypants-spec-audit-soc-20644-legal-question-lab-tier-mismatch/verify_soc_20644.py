import math

SPEC = {
    'id': 'SOC-20644',
    'title': 'Collective Redress in EU Competition Law: An Open Question with Many Possible Solutions',
    'domain': 'Social Sciences',
    'subfield': 'Information Systems & Digital Business',
    'statement': 'Peer-reviewed open frontier (2012, 7 citations) in Business & Management > Information Systems & Digital Business. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20644',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

STOP = {'in', 'of', 'an', 'the', 'with', 'and', 'a', 'to', 'for', 'or', 'many', 'open', 'question', 'possible', 'solutions'}


def toks(s):
    out = []
    for w in s.lower().replace('/', ' ').replace(',', ' ').replace('.', ' ').replace(':', ' ').replace('>', ' ').replace('(', ' ').replace(')', ' ').split():
        if w not in STOP:
            out.append(w)
    return set(out)


# Check 1: the statement never names the actual problem (zero lexical overlap with the title topic)
title_topic = toks(SPEC['title'])
stmt = toks(SPEC['statement'])
overlap1 = title_topic & stmt
print('1) title-topic tokens:', sorted(title_topic))
print('   overlap(title topic, statement) =', sorted(overlap1), '-> size', len(overlap1))

# Check 2: tier3 requires an experimental lab stage, but nothing in the problem has a lab observable
lab_lexicon = {'assay', 'cell', 'cells', 'sample', 'samples', 'protein', 'reagent', 'mouse', 'plasmid',
               'incubation', 'sequencing', 'titration', 'culture', 'in-vitro', 'in-vivo', 'wet-lab'}
problem_text = toks(SPEC['title']) | stmt
lab_hits = lab_lexicon & problem_text
lab_required = 'lab' in SPEC['tier'] and 'experimental lab' in SPEC['criteria']
print('2) tier requires lab stage:', lab_required, '| lab-observable terms in problem:', len(lab_hits))

# Check 3: subfield mismatch (legal/policy topic vs Information Systems & Digital Business)
legal = {'law', 'competition', 'redress', 'eu', 'collective'}
is_terms = {'information', 'systems', 'digital', 'business', 'software', 'platform', 'data', 'it'}
t = toks(SPEC['title'])
print('3) title legal-term hits =', len(legal & t), '| title IS/digital-term hits =', len(is_terms & t))

# Check 4: criteria contain no machine-checkable parameter: no thresholds, metrics, units, or named quantities
digits = sum(c.isdigit() for c in SPEC['criteria'])
metric_words = {'error', 'tolerance', 'threshold', 'score', 'accuracy', 'p-value', 'rmse', 'auc', 'rate', 'bound'}
metric_hits = metric_words & toks(SPEC['criteria'])
print('4) digits in criteria =', digits, '| metric words =', sorted(metric_hits))
print('   verifier_repo:', SPEC['verifier_repo'], '| pending =', 'pending' in SPEC['verifier_repo'])

# Check 5: the criteria define a CONSTANT predicate, so contradictory answers are indistinguishable.
# 'Expert review' has no rubric; model the accept predicate as a function of the criteria's own parameters.
def accept(submission, params):
    # params extracted from criteria: no thresholds/metrics -> nothing to compare against
    if not params:
        return True  # any submission is 'acceptable' or none is; the spec cannot discriminate
    return all(submission.get(k, 0) >= v for k, v in params.items())

params = {w: 1 for w in metric_hits}
opt_in = {'design': 'opt-in'}
opt_out = {'design': 'opt-out'}
none_ = {'design': 'no EU action'}
res = [accept(s, params) for s in (opt_in, opt_out, none_)]
print('5) accept(opt-in, opt-out, no-action) =', res, '-> identical verdict for contradictory answers')

# Size of the unconstrained policy design space (title says 'many possible solutions')
axes = {'standing': 4, 'opt_model': 3, 'funding': 4, 'binding_scope': 3, 'forum': 3, 'ADR_link': 2}
size = math.prod(axes.values())
print('   illustrative design combinations with no ranking criterion:', size)

assert len(overlap1) == 0
assert lab_required and len(lab_hits) == 0
assert len(legal & t) >= 3 and len(is_terms & t) == 0
assert digits == 0 and len(metric_hits) == 0
assert len(set(res)) == 1
print('PROOF: tier3_hybrid_lab / protocol_peer_review demands lab + in-silico stages for a legal-policy question; no metric, no discriminating predicate, pending verifier, mismatched subfield.')
