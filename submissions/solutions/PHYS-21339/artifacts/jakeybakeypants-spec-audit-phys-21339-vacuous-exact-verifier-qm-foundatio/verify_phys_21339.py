from fractions import Fraction as F

# PHYS-21339 spec: title = broad review 'Foundations of Quantum Mechanics: Recent Developments and Open Questions'.
# statement = catalog template, no concrete problem. verification = tier1_formal / exact_numeric_verifier,
# criteria = 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation'.
# verifier_repo = verifiers/pending/... (no target predicate exists).
# Faithful model of the only acceptance rule the criteria define: every claim is exact (Fraction/int) and true.

def criteria_verifier(payload):
    for name, lhs, rhs in payload['claims']:
        if isinstance(lhs, float) or isinstance(rhs, float):
            return False, 'float used (approximation) in ' + name
        if lhs != rhs:
            return False, 'claim false: ' + name
    return True, 'ACCEPTED'

def matvec(M, v):
    return [sum(M[i][j] * v[j] for j in range(len(v))) for i in range(len(M))]

# exact 2-qubit operators Z(x)Z + X(x)X (real rational matrices, basis 00,01,10,11)
ZZ = [[1,0,0,0],[0,-1,0,0],[0,0,-1,0],[0,0,0,1]]
XX = [[0,0,0,1],[0,0,1,0],[0,1,0,0],[1,0,0,0]]
M = [[F(ZZ[i][j] + XX[i][j]) for j in range(4)] for i in range(4)]
phi = [F(1), F(0), F(0), F(1)]          # unnormalised Bell state
Mphi = matvec(M, phi)
lam = Mphi[0] / phi[0]                  # eigenvalue = 2 exactly
assert Mphi == [lam * x for x in phi]
# CHSH operator S = sqrt2*(ZZ+XX) for the optimal settings => S_max^2 = 2*lam^2 = 8 > 4 (classical bound^2)
S2 = 2 * lam * lam

probs_copenhagen = [F(1, 2), F(1, 2)]   # Born rule for |+> in Z basis
probs_bohmian = [F(1, 2), F(1, 2)]      # identical numbers from a different 'interpretation'

payloads = {
    'A_trivial_identity_no_physics': {'claims': [('1+1=2', 1 + 1, 2)]},
    'B_textbook_tsirelson_exact': {'claims': [('CHSH S_max^2 == 8', S2, 8), ('exceeds classical bound 4', S2 > 4, True)]},
    'C_Copenhagen_is_right': {'claims': [('P(0)=1/2', probs_copenhagen[0], F(1, 2)), ('sum=1', sum(probs_copenhagen), 1)]},
    'D_Bohmian_is_right': {'claims': [('P(0)=1/2', probs_bohmian[0], F(1, 2)), ('sum=1', sum(probs_bohmian), 1)]},
    'E_Everett_is_right_same_numbers': {'claims': [('P(0)=1/2', F(1, 2), F(1, 2))]},
}

print('Running spec-literal verifier on mutually unrelated / mutually contradictory submissions:')
acc = 0
for k, p in payloads.items():
    ok, msg = criteria_verifier(p)
    acc += ok
    print(f'  {k:36s} -> {ok} ({msg})')

# Ambiguity in 'zero approximation': floats reject true statements, Fractions accept; irrational values (2*sqrt2) are not expressible
print('float 0.1+0.2==0.3 :', (0.1 + 0.2) == 0.3, '| Fraction :', F(1, 10) + F(2, 10) == F(3, 10))
ok, msg = criteria_verifier({'claims': [('S_max = 2*sqrt2 (float)', 2 * 2 ** 0.5, 2 * 2 ** 0.5)]})
print('Honest statement S_max=2*sqrt2 in float form ->', ok, msg)

print(f'{acc}/{len(payloads)} payloads accepted, including a physics-free identity and three rival interpretations with identical numbers.')
assert acc == len(payloads)
print('PROOF: acceptance is independent of any problem-specific target; the criteria cannot discriminate a solution from a tautology.')
