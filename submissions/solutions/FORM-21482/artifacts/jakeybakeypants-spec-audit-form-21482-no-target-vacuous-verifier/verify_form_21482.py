from fractions import Fraction
import math

# Model of the FORM-21482 criteria: 'exact algebraic/numeric verification with zero
# approximation'. The spec names NO target quantity, NO reference value and NO
# predicate, so the only checkable content is exact internal consistency of a
# submitted claim (claimed value == recomputed value, exactly).

def exact_numeric_verifier(claim):
    # Zero-approximation check: recompute with exact rationals and compare.
    expr, claimed = claim['expr'], Fraction(claim['claimed'])
    recomputed = Fraction(expr[0]) * Fraction(expr[1]) + Fraction(expr[2])
    return recomputed == claimed

# Source: UML&AADL 2007 workshop grand-challenges report (software engineering,
# modelling-language integration). Nothing in it reduces to a number or identity.
unrelated_claims = [
    {'name': 'trivial arithmetic', 'expr': ('2', '3', '1'), 'claimed': '7'},
    {'name': 'unrelated identity', 'expr': ('1/2', '4', '0'), 'claimed': '2'},
    {'name': 'zero', 'expr': ('0', '999', '0'), 'claimed': '0'},
    {'name': 'arbitrary rational', 'expr': ('22', '1/7', '0'), 'claimed': '22/7'},
]

passed = 0
for c in unrelated_claims:
    ok = exact_numeric_verifier(c)
    passed += ok
    print('claim=%-20s verifier_accepts=%s' % (c['name'], ok))

print('accepted %d/%d claims with zero relation to UML/AADL' % (passed, len(unrelated_claims)))

# Identifiability: the number of distinct exact claims accepted is unbounded.
# Count distinct accepted (a,b,c) triples in a small box to quantify.
count = 0
for a in range(1, 31):
    for b in range(1, 31):
        for c in range(0, 31):
            if exact_numeric_verifier({'expr': (str(a), str(b), str(c)), 'claimed': str(a * b + c)}):
                count += 1
print('distinct accepted vacuous claims in a 30x30x31 box:', count)

# Statement-content check: the catalog statement carries no problem-specific
# information (no quantity, no bound, no object) beyond year/citations/field.
statement = ('Peer-reviewed open frontier (2007, 14 citations) in Computer Science > '
             'Software Engineering. Ready for anti-loophole formalization, benchmarking, '
             'or verifiable breakthroughs.')
digits = [t for t in statement.replace(',', ' ').replace('(', ' ').split() if t.isdigit()]
print('numeric tokens in statement:', digits, '(only year and citation count)')

assert passed == len(unrelated_claims)
assert count == 30 * 30 * 31
print('PROOF: tier1_formal/exact_numeric_verifier has no target; any true exact claim passes (non-falsifiable).')
