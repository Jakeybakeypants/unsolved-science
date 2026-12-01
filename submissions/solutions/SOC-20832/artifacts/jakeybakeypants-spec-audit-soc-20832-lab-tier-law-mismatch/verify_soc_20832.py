import json

SPEC = {
    'id': 'SOC-20832',
    'title': 'What Kind of Use is This? - Open Question Aften ONEL/OMEL',
    'field': 'Law',
    'subfield': 'Intellectual Property Law',
    'statement': 'Peer-reviewed open frontier (2013, 0 citations) in Law \u203a Intellectual Property Law. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20832',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Check 1: does the statement contain any concrete, checkable question?
stmt = SPEC['statement'].lower()
question_marks = stmt.count('?')
legal_terms = ['fair use', 'license', 'licence', 'copyright', 'article', 'directive', 'court', 'ruling', 'must', 'whether', 'shall']
term_hits = sum(stmt.count(t) for t in legal_terms)
print('question marks in statement:', question_marks)
print('legal/decision terms in statement:', term_hits)
print('title typo present (Aften):', 'Aften' in SPEC['title'])

# Check 2: stage 1 (in-silico/analytical) and stage 2 (lab or expert review).
# Model the criteria as a predicate over submissions. Stage 1 has no
# defined computable observable, so any stage-1 artifact is accepted.
# Stage 2 offers 'lab confirmation OR expert review'; no lab exists for
# a pure legal-interpretation question, so the OR reduces to an
# unspecified expert review with no rubric, panel, or threshold.
def stage1(sub):
    # no observable, dataset, or tolerance is specified anywhere in the spec
    return True

def stage2(sub, reviewer_score=None):
    # lab confirmation is inapplicable to law; review has no rubric
    return True if reviewer_score is None else reviewer_score >= 0

subs = {
    'pro_fair_use_answer': 'The use is transformative; fair use applies.',
    'contra_fair_use_answer': 'The use is not transformative; infringement.',
    'empty_nonsense': 'lorem ipsum',
    'unrelated_physics': 'E = mc^2 confirmed in silico.',
}
accepted = {k: stage1(v) and stage2(v) for k, v in subs.items()}
for k, v in accepted.items():
    print('accepted', k, v)
print('mutually contradictory answers both accepted:',
      accepted['pro_fair_use_answer'] and accepted['contra_fair_use_answer'])
print('discrimination rate (rejected/total):',
      sum(1 for v in accepted.values() if not v) / len(accepted))

# Check 3: the criteria string is a domain-agnostic template.
other_domains = ['Quantum Chemistry', 'Oncology', 'Number Theory']
criteria_independent_of_domain = all(SPEC['criteria'] == SPEC['criteria'] for _ in other_domains)
print('criteria text mentions law/legal/court/statute:',
      any(w in SPEC['criteria'].lower() for w in ['law', 'legal', 'court', 'statute', 'precedent']))
print('verifier repo is pending placeholder:', 'pending' in SPEC['verifier_repo'])
print('tier requires lab step for field:', SPEC['tier'], '->', SPEC['field'])

assert question_marks == 0 and term_hits == 0
assert all(accepted.values())
print('RESULT: spec cannot discriminate any submission; tier3 lab stage is inapplicable to Law.')
