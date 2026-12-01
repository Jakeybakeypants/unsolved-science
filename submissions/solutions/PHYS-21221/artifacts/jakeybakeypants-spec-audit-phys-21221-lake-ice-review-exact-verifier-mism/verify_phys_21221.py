from fractions import Fraction
import re

TITLE = 'One-Hundred Fundamental, Open Questions to Integrate Methodological Approaches in Lake Ice Research'
CRITERIA = ('Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification '
            'with zero approximation, submitted via reproducible PR.')
STATEMENT = ('Peer-reviewed open frontier (2025, 16 citations) in Earth & Planetary Sciences > '
             'Atmospheric Science & Meteorology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.')


def literal_verifier(payload):
    # Faithful implementation of the only acceptance rule in the spec:
    # exact rational arithmetic, zero approximation. No lake-ice-specific input is defined.
    ok = True
    for c in payload['claims']:
        lhs = sum(Fraction(x) for x in c['lhs'])
        rhs = Fraction(c['rhs'])
        ok = ok and (lhs == rhs)
    return ok


def tokens(s):
    return set(re.findall(r'[a-z]+', s.lower()))


# 1. Spec text has no lake-ice content
domain_words = {'lake', 'ice', 'freeze', 'thaw', 'phenology', 'thickness', 'remote', 'sensing'}
print('Domain words in criteria      :', sorted(tokens(CRITERIA) & domain_words))
print('Domain words in statement     :', sorted(tokens(STATEMENT) & domain_words))
print('Title is a 100-question list  : yes (no single formal claim is specified)')

# 2. Trivial payload unrelated to lake ice passes the literal exact verifier
trivial = {'claims': [{'lhs': ['1/3', '2/3'], 'rhs': '1'}]}
res_trivial = literal_verifier(trivial)
print('Trivial 1/3+2/3=1 accepted    :', res_trivial)

# 3. Unidentifiability: two contradictory exact Stefan-law 'answers' both pass.
# Stefan: h^2 = 2*k*FDD/(rho*L); h in m, FDD in K*s. Rational inputs, exact arithmetic.
rho = Fraction(917)
L = Fraction(334000)
FDD = Fraction(300) * 86400   # 300 K-day


def h2(k):
    return 2 * k * FDD / (rho * L)


kA, kB = Fraction(21, 10), Fraction(23, 10)  # two plausible ice conductivities (W/m/K)
claimA = {'claims': [{'lhs': [str(h2(kA))], 'rhs': str(h2(kA))}]}
claimB = {'claims': [{'lhs': [str(h2(kB))], 'rhs': str(h2(kB))}]}
res_a, res_b = literal_verifier(claimA), literal_verifier(claimB)
print('Stefan model A accepted       :', res_a, 'h = %.4f m' % float(h2(kA)) ** 0.5 if False else '')
print('h_A = %.4f m, h_B = %.4f m' % (float(h2(kA)) ** 0.5, float(h2(kB)) ** 0.5))
print('Stefan model B accepted       :', res_b)
print('Both contradictory values pass:', res_a and res_b, '| h2 differ by %.2f%%' % (100 * float(h2(kB) / h2(kA) - 1)))

assert not (tokens(CRITERIA) & domain_words)
assert res_trivial and res_a and res_b and h2(kA) != h2(kB)
print('PROOF: verifier accepts arbitrary exact identities; it cannot test any lake-ice question.')
