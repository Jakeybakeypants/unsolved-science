from fractions import Fraction
import math

# PHYS-20175: ECT* mini-proceedings (arXiv:1003.2328) wrapped as tier1_formal / exact_numeric_verifier.
# Criteria: 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation'.
# The spec names no target quantity, theorem, or reference constants, so a literal verifier has nothing to check.

def literal_verifier(payload):
    """Literal implementation of the criteria: exact rational check, zero approximation."""
    lhs = sum((Fraction(t) for t in payload["terms"]), Fraction(0))
    return lhs == Fraction(payload["equals"])

# Part 1: vacuous payloads with no hadronic-atom or kaonic-nucleus content pass.
trivial = [
    {"terms": ["1/2", "1/2"], "equals": "1"},
    {"terms": ["1/3", "1/6"], "equals": "1/2"},
    {"terms": ["7", "-7"], "equals": "0"},
]
print("PART 1: payloads unrelated to hadronic atoms / kaonic nuclei")
for p in trivial:
    print("  payload", p, "-> verifier accepts:", literal_verifier(p))
assert all(literal_verifier(p) for p in trivial)
# The payload schema has no field tying it to a specific claim in the source paper.
print("  => the tier1 criteria cannot distinguish a trivial identity from a real result.")

# Part 2: a genuine observable in this field (kaonic hydrogen 1s Coulomb binding
# E = alpha^2 * mu / 2) is not an exact rational. It depends on measured inputs
# (alpha, m_K, m_p) whose values the spec does not fix.
alpha = 1 / 137.035999
m_p = 938.272  # MeV
mK_a, mK_b = 493.661, 493.693  # MeV, two values within the +-0.016 MeV uncertainty of m_K

def E1s_eV(mK):
    mu = mK * m_p / (mK + m_p)
    return 0.5 * alpha ** 2 * mu * 1e6  # eV

Ea, Eb = E1s_eV(mK_a), E1s_eV(mK_b)
print("\nPART 2: kaonic hydrogen 1s Coulomb binding energy (eV)")
print("  m_K=%.3f MeV -> E=%.4f eV" % (mK_a, Ea))
print("  m_K=%.3f MeV -> E=%.4f eV" % (mK_b, Eb))
print("  difference = %.4f eV, both inside the PDG mass uncertainty" % (Eb - Ea))
# Fixing the target to one of them as a rational, the other fails an 'exact, zero approximation' check.
target = Fraction(Ea).limit_denominator(10 ** 6)
ok_a = Fraction(Ea).limit_denominator(10 ** 6) == target
ok_b = Fraction(Eb).limit_denominator(10 ** 6) == target
print("  exact check vs target from m_K=%.3f: A passes=%s, B passes=%s" % (mK_a, ok_a, ok_b))
assert ok_a and not ok_b
# The SIDDHARTA shift measurement carries about +-36 eV stat error, so 'zero approximation'
# against experiment is undefined. The criteria never say which constants or which
# observable the check is exact against.
print("\nCONCLUSION: the exact verifier is vacuous (Part 1) or ill-posed for real observables (Part 2).")
