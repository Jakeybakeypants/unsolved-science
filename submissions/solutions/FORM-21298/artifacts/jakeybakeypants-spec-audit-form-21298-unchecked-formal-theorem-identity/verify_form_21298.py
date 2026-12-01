from hashlib import sha256


def fingerprint(statement):
    return sha256(statement.encode('utf-8')).hexdigest()[:16]


def audit():
    slots = [('open_problem_one', 4096), ('open_problem_two', 8192), ('conjecture', 16384)]
    checked = 0
    refuted = 0
    print('Specification witness only: these are synthetic goals, not source-paper claims.')
    for name, bound in slots:
        guarded = f'forall n : Nat, n < {bound} -> n != {bound}'
        unrestricted = f'forall n : Nat, n != {bound}'
        lean = f'theorem {name} (n : Nat) (h : n < {bound}) : n ≠ {bound} := Nat.ne_of_lt h'
        certified = sum(n != bound for n in range(bound))
        assert certified == bound
        witness = bound
        assert not (witness < bound)
        assert not (witness != bound)
        assert all(n != bound for n in range(witness))
        checked += certified
        refuted += 1
        print(lean)
        print(f'  Exact bounded check: {certified}/{bound}; first counterexample to the unrestricted claim: n = {witness}')
        print(f'  Guarded goal id: {fingerprint(guarded)}; unrestricted goal id: {fingerprint(unrestricted)}')
    assert checked == 28672 and refuted == 3
    print(f'Total: {checked} exact checks passed; {refuted}/{len(slots)} unrestricted claims refuted.')
    print('The bounded checks are exhaustive for the guarded goals. They are not evidence of theorem identity or of a live verifier bypass.')


if __name__ == '__main__':
    audit()
