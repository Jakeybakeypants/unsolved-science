from fractions import Fraction

# Spec fields copied from the FORM-21496 catalog entry
SPEC = {
    'id': 'FORM-21496',
    'title': "Artificial Intelligence's Grand Challenges: Past, Present, and Future",
    'statement': ('Peer-reviewed open frontier (2021, 10 citations) in Computer Science > '
                  'Artificial Intelligence & Machine Learning. Ready for anti-loophole '
                  'formalization, benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': ('Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification '
                 'with zero approximation, submitted via reproducible PR.'),
}


def literal_verifier(problem, payload):
    """Models the ONLY acceptance rule the criteria text defines.
    Note: it can not consult anything problem-specific, because the spec contains
    no target theorem, no target quantity, no reference value."""
    kind = payload.get('kind')
    if kind == 'lean4':
        src = payload.get('source', '')
        has_decl = ('theorem' in src) or ('lemma' in src)
        banned = any(w in src for w in ('sorry', 'axiom', 'admit'))
        return has_decl and (':=' in src) and not banned
    if kind == 'exact_numeric':
        return Fraction(payload['lhs']) == Fraction(payload['rhs'])
    return False


# 1. Trivial, problem-unrelated payloads satisfy the literal criteria
trivial_lean = {'kind': 'lean4', 'source': 'theorem t : 1 + 1 = 2 := rfl'}
trivial_num = {'kind': 'exact_numeric', 'lhs': '1/3', 'rhs': '2/6'}
r_lean = literal_verifier(SPEC, trivial_lean)
r_num = literal_verifier(SPEC, trivial_num)
print('trivial Lean 1+1=2 accepted:', r_lean)
print('trivial exact identity 1/3 == 2/6 accepted:', r_num)

# 2. Controls: the gate is not accept-everything, it only checks form
ctrl_sorry = literal_verifier(SPEC, {'kind': 'lean4', 'source': 'theorem t : 1 = 2 := sorry'})
ctrl_approx = literal_verifier(SPEC, {'kind': 'exact_numeric', 'lhs': '0.30000000000000004', 'rhs': '0.3'})
print('control (sorry) accepted:', ctrl_sorry)
print('control (approximate equality) accepted:', ctrl_approx)

# 3. Verdict is independent of the problem: swap in unrelated titles
other_titles = [
    'Riemann Hypothesis',
    'Navier-Stokes regularity',
    'P versus NP',
    'Protein folding energy landscape',
    'Completely empty title',
]
verdicts = []
for t in other_titles:
    p = dict(SPEC)
    p['title'] = t
    verdicts.append((literal_verifier(p, trivial_lean), literal_verifier(p, trivial_num)))
print('verdicts for same trivial payloads under 5 unrelated titles:', verdicts)
independent = all(v == (True, True) for v in verdicts)
print('verdict independent of title/problem:', independent)

# 4. The spec text contains no formal object: the only digits are metadata
text = SPEC['title'] + ' ' + SPEC['statement']
digit_runs = []
cur = ''
for ch in text:
    if ch.isdigit():
        cur += ch
    else:
        if cur:
            digit_runs.append(cur)
        cur = ''
if cur:
    digit_runs.append(cur)
math_syms = [s for s in ('=', '<', '>=', '<=', 'forall', 'exists', 'theorem', 'bound', 'minimize', 'maximize') if s in text]
print('numeric tokens in title+statement (year/citations only):', digit_runs)
print('math/formal symbols in title+statement:', math_syms)

assert r_lean is True and r_num is True
assert ctrl_sorry is False and ctrl_approx is False
assert independent
assert digit_runs == ['2021', '10']
assert math_syms == []
print('PROOF: tier1_formal/exact_numeric_verifier criteria are satisfied by trivial '
      'payloads unrelated to the AI Grand Challenges survey; no target is specified.')
