import math
from fractions import Fraction

# FORM-21092: NLP / machine interpretation (translation) problem paired with
# tier1_formal + exact_numeric_verifier ('zero approximation').
# Demonstrates (1) the verifier criterion is vacuous / trivially satisfiable and
# (2) the target quantity is not defined, so any exact claim is unidentifiable.

problem = {
    'statement': 'Peer-reviewed open frontier (2020, 0 citations) in Computer Science > Natural Language Processing. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Check 1: statement contains no concrete mathematical target
math_tokens = ['theorem', 'prove', 'bound', 'equals', 'for all', 'there exists', 'minimum', 'maximum', 'conjecture', 'BLEU', 'accuracy', 'dataset', 'metric']
found = [t for t in math_tokens if t.lower() in problem['statement'].lower()]
print('concrete target tokens in statement:', found)
assert found == []

# Check 2: any trivially true exact identity passes an exact-arithmetic check
# with zero approximation, so the criterion cannot discriminate.
trivial_claims = [
    (Fraction(1, 3) + Fraction(2, 3), Fraction(1)),
    (Fraction(7, 1) * Fraction(1, 7), Fraction(1)),
    (Fraction(0), Fraction(0)),
]
passed = sum(1 for a, b in trivial_claims if a == b)
print('trivial exact claims accepted by zero-approximation check: %d/%d' % (passed, len(trivial_claims)))
assert passed == len(trivial_claims)

# Check 3: machine-translation quality is empirical; exact equality of an
# empirical score is not well-defined (depends on reference set / tokenizer).
ref = 'o gato sentou no tapete'.split()
hyp = 'o gato sentou no tapete'.split()
def unigram_prec(h, r):
    return Fraction(sum(1 for w in h if w in r), len(h))
print('exact precision, same-token view:', unigram_prec(hyp, ref))
# Different tokenization of identical text changes the 'exact' score
hyp2 = list('o gato sentou no tapete')
ref2 = ref
print('exact precision, char-token view vs word ref:', unigram_prec(hyp2, ref2))
assert unigram_prec(hyp, ref) != unigram_prec(hyp2, ref2)

print('RESULT: tier1_formal/exact_numeric_verifier is mismatched with an empirical NLP survey topic; no identifiable target; criterion is vacuous and gameable.')
