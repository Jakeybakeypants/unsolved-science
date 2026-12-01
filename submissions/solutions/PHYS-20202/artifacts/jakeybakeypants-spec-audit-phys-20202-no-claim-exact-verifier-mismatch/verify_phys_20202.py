import random
from fractions import Fraction as F

SPEC = {
    'statement': 'Peer-reviewed open frontier (2020, 2 citations) in Physics & Astronomy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/phys-20202',
}


def exact_numeric_verifier(lhs, rhs):
    # The ONLY thing the criteria define: exact (zero-approximation) equality.
    # No target quantity, theorem, model class or acceptance predicate is specified.
    return lhs == rhs


# 1. Spec contains no concrete claim to verify
print('Statement mentions a target theorem/quantity:',
      any(w in SPEC['statement'].lower() for w in ('theorem', 'prove', 'derive', 'show that', 'equation')))
print('Tier is formal (Lean/Coq) but adapter is numeric:',
      SPEC['tier'] == 'tier1_formal' and 'numeric' in SPEC['adapter'])
print('verifier_repo is pending (no verifier code exists):', 'pending' in SPEC['verifier_repo'])

# 2. Vacuous exact identities pass
vac = exact_numeric_verifier(F(1) + F(1), F(2))
print('Vacuous 1+1=2 accepted:', vac)

# 3. Fixed-seed bulk of random exact identities all pass: zero physical content
rng = random.Random(0)
passed = 0
for _ in range(1000):
    a, b, c = (F(rng.randint(-50, 50), rng.randint(1, 50)) for _ in range(3))
    if exact_numeric_verifier(a * b + a * c, a * (b + c)):
        passed += 1
print('Random exact ring identities accepted: %d / 1000' % passed)

# 4. Born-rule normalisation with rational amplitudes (3/5, 4/5)
amps = [F(3, 5), F(4, 5)]
probs = [x * x for x in amps]
born = exact_numeric_verifier(sum(probs), F(1))
print('Born normalisation 9/25+16/25=1 accepted:', born)

# 5. Contradictory physical stances both certified by the same verifier:
# (a) classical law of total probability: P = P1 + P2 (interference term 0)
# (b) quantum two-path rule: P = |a1+a2|^2 = P1+P2+2 a1 a2 (interference term != 0)
a1, a2 = F(1, 2), F(1, 2)
P1, P2 = a1 * a1, a2 * a2
P_quantum = (a1 + a2) ** 2
classical_ok = exact_numeric_verifier(P1 + P2, P1 + P2)  # tautology, 'classical additivity'
quantum_ok = exact_numeric_verifier(P_quantum, P1 + P2 + 2 * a1 * a2)
print('Classical additivity claim accepted:', classical_ok)
print('Quantum interference claim accepted:', quantum_ok)
print('Interference term (exact):', P_quantum - (P1 + P2))
print('Violates classical additivity yet both accepted:', P_quantum != P1 + P2 and classical_ok and quantum_ok)

# Control: the verifier is not constant-True, only claim-agnostic
print('Control (1+1=3) rejected:', not exact_numeric_verifier(F(2), F(3)))

assert vac and passed == 1000 and born and classical_ok and quantum_ok
assert P_quantum != P1 + P2
assert not exact_numeric_verifier(F(2), F(3))
print('PROOF: exact verifier accepts any true rational identity; no problem-specific claim is bound, so passing it certifies nothing about emergence of quantum theory from classical probability.')
