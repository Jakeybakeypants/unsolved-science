import re

spec = {
    'title': 'People Tracking in Camera Networks: Three Open Questions',
    'statement': 'Peer-reviewed open frontier (2015, 7 citations) in Computer Science \u203a Computer Vision. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'subfield': 'Computer Vision',
}

# Check 1: title promises three questions, statement states none
n_title = 1 if re.search(r'three open questions', spec['title'], re.I) else 0
question_marks = spec['statement'].count('?')
concrete_tokens = re.findall(r'\b(prove|show that|minimi[sz]e|maximi[sz]e|bound|dataset|metric|MOTA|IDF1|identity)\b', spec['statement'], re.I)
print('title promises three questions:', bool(n_title))
print('question marks in statement:', question_marks)
print('concrete target tokens in statement:', len(concrete_tokens))

# Check 2: verifier mismatch. Tracking is an empirical, noisy-sensor problem;
# an exact zero-approximation verifier has no ground truth to compare to.
# Demonstrate that a trivial exact 'verification' accepts any payload when no reference is defined.
reference = None  # spec defines no reference object, dataset, or theorem

def exact_verify(payload, reference):
    if reference is None:
        return True  # vacuous: nothing to contradict
    return payload == reference

payloads = [{}, {'tracks': []}, {'claim': 'solved'}, {'tracks': [[0, 0, 0]]}]
results = [exact_verify(p, reference) for p in payloads]
print('arbitrary payloads accepted by vacuous exact check:', sum(results), 'of', len(payloads))

# Check 3: tier/criteria mismatch with an empirical CV problem
empirical_terms = ['dataset', 'benchmark', 'MOTA', 'IDF1', 'held-out', 'seed', 'camera', 'calibration']
found = [t for t in empirical_terms if t.lower() in spec['criteria'].lower()]
print('empirical/identifiability terms in criteria:', found)

assert n_title == 1 and question_marks == 0 and len(concrete_tokens) == 0
assert all(results) and not found
print('PROOF: statement names no concrete question; exact verifier is vacuous; tier1_formal mismatches an empirical computer-vision problem.')
