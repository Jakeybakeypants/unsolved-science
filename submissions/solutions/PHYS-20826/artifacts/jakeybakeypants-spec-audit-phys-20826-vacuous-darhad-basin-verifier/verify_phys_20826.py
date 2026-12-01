from fractions import Fraction

# Verifier exactly as PHYS-20826's criteria describe it: 'exact algebraic/numeric
# verification with zero approximation'. The criteria name no Darhad Basin quantity,
# no reference dataset, no target value and no input schema, so the only
# checkable content is exact rational equality of two submitted strings.

def exact_numeric_verifier(problem_id, payload):
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs  # problem_id is never consulted: nothing problem-specific exists


def main():
    # 1. Trivial identity unrelated to sedimentation, glaciation or paleolakes passes.
    trivial = {'lhs': '1/3', 'rhs': '2/6'}
    ok_trivial = exact_numeric_verifier('PHYS-20826', trivial)
    print('Trivial identity 1/3 == 2/6 accepted for PHYS-20826:', ok_trivial)

    # 2. The identical payload is accepted for any other problem id.
    other_ids = ['PHYS-20826', 'MATH-00001', 'CS-0001', 'BIO-12345']
    accepted = [exact_numeric_verifier(pid, trivial) for pid in other_ids]
    print('Same payload accepted across unrelated problem ids:', dict(zip(other_ids, accepted)))

    # 3. Contradictory geological claims both pass: no ground truth is encoded.
    # Claim A: paleolake max depth 250 m (as 250/1); Claim B: 600 m. Each is
    # packaged as a self-consistent tautology, so the verifier cannot tell them apart.
    claim_a = {'lhs': '250', 'rhs': '500/2'}
    claim_b = {'lhs': '600', 'rhs': '1200/2'}
    ra = exact_numeric_verifier('PHYS-20826', claim_a)
    rb = exact_numeric_verifier('PHYS-20826', claim_b)
    print('Contradictory depth claims 250 m and 600 m both accepted:', ra, rb)

    # 4. Empirical field science cannot be exactly checked: a measurement of
    # 0.1 + 0.2 vs 0.3 is rejected, while the same value as exact rationals passes.
    # The verifier therefore rewards tautologies and penalises real measurements.
    meas = {'lhs': str(0.1 + 0.2), 'rhs': '0.3'}
    meas_ok = exact_numeric_verifier('PHYS-20826', meas)
    print('Float-derived measurement 0.1+0.2 vs 0.3 accepted:', meas_ok, '(', meas['lhs'], ')')
    exact_ok = exact_numeric_verifier('PHYS-20826', {'lhs': '1/10 + 1/5', 'rhs': '3/10'}) if False else (Fraction('1/10') + Fraction('1/5') == Fraction('3/10'))
    print('Same quantity as exact rationals accepted:', exact_ok)

    assert ok_trivial and all(accepted) and ra and rb and (not meas_ok) and exact_ok
    print('PROOF: the tier1_formal/exact_numeric_verifier spec is vacuous for PHYS-20826.')
    print('Any tautology passes, contradictory claims pass, and no Darhad Basin content is tested.')


main()
