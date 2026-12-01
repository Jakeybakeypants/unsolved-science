def apply_matrix(x, y):
    return (2 * x + y, x + y)


def residual(candidate, target):
    lhs = apply_matrix(*candidate)
    return sum(abs(u - v) for u, v in zip(lhs, target))


def main():
    # Illustrative exact checks, not a model of Plato's hook or the pending verifier.
    # The matrix is fixed and invertible: its determinant is one.
    target = (0, 0)
    cases = [(n, -n) for n in range(-128, 129)]
    local_errors = [residual(case, apply_matrix(*case)) for case in cases]
    fixed_errors = [residual(case, target) for case in cases]
    local_pass = sum(error == 0 for error in local_errors)
    fixed_pass = sum(error == 0 for error in fixed_errors)
    assert local_pass == 257 and fixed_pass == 1
    assert max(fixed_errors) == 128
    print(f'Exact checks against submission-selected targets: {local_pass}/{len(cases)} pass')
    print(f'Exact checks against a single fixed target: {fixed_pass}/{len(cases)} pass')
    print(f'Maximum fixed-target residual among locally exact certificates: {max(fixed_errors)}')
    print('Witness: candidate (128, -128) exactly satisfies target (128, 0), but not target (0, 0).')
    print('Zero approximation does not bind a certificate to the intended problem.')


if __name__ == '__main__':
    main()
