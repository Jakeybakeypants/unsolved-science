import math

spec = {
    'id': 'SOC-20354',
    'title': "The role of innovation in for-profit firms' tackling of grand challenges: Special issue editorial",
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'year': 2024,
    'cites': 13,
    'statement': "Peer-reviewed open frontier (2024, 13 citations) in Business & Management > Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20354',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# 1. Statement has no concrete, checkable target
target_words = ['prove', 'show that', 'estimate', 'hypothesis', 'effect', 'measure', 'whether', 'bound', 'theorem', 'dataset', 'threshold', 'p<', 'conjecture']
hits = [w for w in target_words if w in spec['statement'].lower()]
print('concrete-target keywords in statement:', len(hits), hits)

# 2. Statement is a pure template: remove field/year/cites and it is problem-independent
def normalize(s, year, cites, fld, sub):
    s = s.replace(str(year), 'Y').replace(str(cites), 'N')
    s = s.replace(fld, 'F').replace(sub, 'S')
    return s

other = "Peer-reviewed open frontier (2021, 240 citations) in Physics > Optics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
a = normalize(spec['statement'], 2024, 13, 'Business & Management', 'Entrepreneurship & Innovation')
b = normalize(other, 2021, 240, 'Physics', 'Optics')
print('normalized A:', a)
print('normalized B:', b)
print('templates identical across unrelated problems:', a == b)

# 3. Title identifies a journal special-issue editorial (no theorem/experiment)
print('title is editorial:', 'editorial' in spec['title'].lower())

# 4. Tier/criteria mismatch: lab/in-silico stages for a social-science editorial
lab_terms = ['in-silico', 'experimental lab', 'lab confirmation']
mismatch = [t for t in lab_terms if t in spec['criteria'].lower() or t.replace('experimental ', '') in spec['criteria'].lower()]
print('wet-lab/in-silico terms in criteria:', mismatch, '| domain =', spec['domain'])

# 5. No quantitative acceptance criterion and verifier not implemented
nums_in_criteria = [c for c in spec['criteria'] if c.isdigit()]
print('numeric thresholds in criteria:', len(nums_in_criteria))
print('verifier is pending stub:', 'pending' in spec['verifier_repo'])

# 6. Gaming: expert-review stage is unconstrained, any text passes if reviewer is lenient
# Model: acceptance = reviewer_score >= unspecified threshold -> pass rate depends wholly on free parameter
scores = [0.2, 0.5, 0.8]
for thr in [0.1, 0.5, 0.9]:
    rate = sum(1 for s in scores if s >= thr) / len(scores)
    print('unspecified threshold', thr, '-> accept rate', round(rate, 3))

assert not hits and a == b and mismatch and not nums_in_criteria
print('PROOF: spec has no target, is template-identical, tier mismatched, and acceptance is unidentifiable')
