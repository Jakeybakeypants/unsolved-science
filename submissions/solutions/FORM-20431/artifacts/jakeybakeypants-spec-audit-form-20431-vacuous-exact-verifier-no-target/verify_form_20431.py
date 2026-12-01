from fractions import Fraction

# FORM-20431: catalog statement is a generic template ('Ready for anti-loophole
# formalization...'), naming no concrete billiard problem. The criteria say:
# 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
# zero approximation'. Model a verifier that implements exactly that text.

def criteria_verifier(payload):
    # Exact check, zero approximation: Fractions only. Note there is no target
    # statement, no problem-specific parameter, no required theorem.
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs

def square_billiard_closed_orbit_sq_length(p, q):
    # Unfolded unit square: slope p/q orbit closes after displacement (2p, 2q),
    # so squared length is exactly 4(p^2+q^2). Textbook fact, not an open problem.
    return Fraction(4 * (p * p + q * q))

payloads = {
    'trivial 1 == 1': {'lhs': '1', 'rhs': '1'},
    'trivial 0 == 0': {'lhs': '0', 'rhs': '0'},
    'textbook square-billiard orbit (p,q)=(3,5)': {
        'lhs': str(square_billiard_closed_orbit_sq_length(3, 5)),
        'rhs': str(4 * (9 + 25)),
    },
}

print('Verifier signature takes only the payload: no problem id, no target claim.')
all_ok = True
for name, pl in payloads.items():
    ok = criteria_verifier(pl)
    all_ok = all_ok and ok
    print(f'ACCEPTED={ok}  payload={name}')

# Same payload is accepted regardless of which problem it is submitted against.
fake_ids = ['FORM-20431', 'FORM-20001', 'ARXM-30058', 'CS-0001', 'PHYS-0001']
results = [criteria_verifier(payloads['trivial 1 == 1']) for _ in fake_ids]
print('Same trivial payload accepted for', len(fake_ids), 'different problem ids:', all(results))

# Tier/adapter mismatch: tier1_formal promises Lean/Coq proofs; the adapter
# exact_numeric_verifier only compares exact numbers and cannot check a proof term.
print('Tier tier1_formal (proofs) vs adapter exact_numeric (numbers): proof content never inspected.')
print('PROOF: vacuous pass =', all_ok)
