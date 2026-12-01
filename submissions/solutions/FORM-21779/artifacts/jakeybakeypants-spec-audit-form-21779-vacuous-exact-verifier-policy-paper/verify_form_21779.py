import random
from fractions import Fraction

# Spec fields copied from the FORM-21779 catalog entry
SPEC = {
    'title': 'Exploring digital sovereignty: open questions for design in digital healthcare',
    'statement': 'Peer-reviewed open frontier (2021, 17 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/form-21779',
}

# 1. The spec names no formal object, target quantity, or theorem to prove.
formal_terms = ['theorem', 'conjecture', 'bound', 'equation', 'inequality', 'integer',
                'function', 'graph', 'algorithm', 'matrix', 'probability', 'complexity',
                'lemma', 'target value', 'sovereignty index']
text = (SPEC['title'] + ' ' + SPEC['statement'] + ' ' + SPEC['criteria']).lower()
found = [t for t in formal_terms if t in text]
print('formal/mathematical terms present in title+statement+criteria:', found)
assert not found
print('verifier is pending (no code):', SPEC['verifier_repo'])

# 2. Literal implementation of the only stated criterion.
# Exact rational equality, zero tolerance, and nothing ties the claim to the problem.
def literal_exact_numeric_verifier(payload):
    return Fraction(payload['lhs']) == Fraction(payload['rhs'])

def literal_formal_proof_verifier(src):
    # The only generic check any Lean/Coq adapter can do without a target theorem statement:
    # the file contains a theorem and has no sorry/admit/axiom.
    s = src.lower()
    return ('theorem' in s or 'lemma' in s) and not any(b in s for b in ['sorry', 'admit', 'axiom'])

# 3. Mutually contradictory, content-free 'answers' to the open design question.
submissions = {
    'A: digital sovereignty requires data localisation (index=1)': {'lhs': '1', 'rhs': '1'},
    'B: digital sovereignty forbids data localisation (index=0)': {'lhs': '0', 'rhs': '0'},
    'C: unrelated arithmetic 2 == 4/2': {'lhs': '2', 'rhs': '4/2'},
    'D: empty claim 0 == 0': {'lhs': '0', 'rhs': '0'},
}
for name, p in submissions.items():
    print('exact_numeric_verifier accepts', name, '->', literal_exact_numeric_verifier(p))
    assert literal_exact_numeric_verifier(p)

lean = 'theorem trivial_sovereignty : (1 : Nat) = 1 := rfl'
print('formal proof verifier accepts trivial Lean theorem ->', literal_formal_proof_verifier(lean))
assert literal_formal_proof_verifier(lean)

# 4. Acceptance rate on random true identities is 100%, so it is independent of the problem.
random.seed(0)
n = 2000
ok = 0
for _ in range(n):
    a = random.randint(1, 10**6)
    b = random.randint(1, 10**6)
    ok += literal_exact_numeric_verifier({'lhs': str(Fraction(a, b)), 'rhs': str(Fraction(2 * a, 2 * b))})
print('random trivially-true identities accepted: %d/%d = %.1f%%' % (ok, n, 100.0 * ok / n))
assert ok == n

# 5. Soundness check: a true negation is also accepted, so acceptance carries no signal about the question.
print('contradictory claims A and B both pass; the verifier cannot discriminate between them')
print('RESULT: tier1_formal/exact_numeric_verifier is vacuous for this qualitative design/policy paper.')
