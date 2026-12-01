from fractions import Fraction


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def mock_exact_numeric_verifier(problem_id, payload):
    """Faithful model of the only acceptance rule the FORM-21715 spec states:
    'exact algebraic/numeric verification with zero approximation'.
    The spec names no target statement, so the only thing a verifier can do
    is test that the submitted exact rational pairs are equal."""
    checks = payload.get('checks', [])
    return all(Fraction(l) == Fraction(r) for l, r in checks)


PID = 'FORM-21715'

# Submission A: a universal claim that is FALSE (Euler's polynomial), backed by
# 40 exact integer checks that all hold.
claim_a = {
    'claim': 'n^2+n+41 is prime for every integer n>=0',
    'checks': [(int(is_prime(n * n + n + 41)), 1) for n in range(40)],
}

# Submission B: the logical negation of A, backed by one exact check.
claim_b = {
    'claim': 'there exists n>=0 with n^2+n+41 composite',
    'checks': [(int(is_prime(40 * 40 + 40 + 41)), 0)],
}

# Submission C: unrelated to anything in the source survey, and with zero checks.
claim_c = {'claim': 'any statement whatsoever', 'checks': []}

ra = mock_exact_numeric_verifier(PID, claim_a)
rb = mock_exact_numeric_verifier(PID, claim_b)
rc = mock_exact_numeric_verifier(PID, claim_c)

print('A (false universal claim, 40 exact checks) accepted:', ra)
print('   first failure of A is n=40 ->', 40 * 40 + 40 + 41, '= 41*41 =', 41 * 41)
print('B (negation of A) accepted:', rb)
print('C (empty, unrelated claim) accepted:', rc)
print('A and B are contradictory yet both pass for', PID)

assert ra and rb and rc
assert 40 * 40 + 40 + 41 == 41 * 41 and not is_prime(41 * 41)
print('PROOF: acceptance depends only on the submitter-chosen finite check list; no target statement is bound to FORM-21715.')
