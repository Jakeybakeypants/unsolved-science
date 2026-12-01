def basis(index):
    return {index: 1}


def apply_operator(n, vector, adjoint=False):
    result = {k: value for k, value in vector.items() if k < n}
    if adjoint:
        if 0 in vector:
            result[n] = vector[0]
    elif n in vector:
        result[0] = result.get(0, 0) + vector[n]
    return result


def squared_error(actual, expected):
    return sum((actual.get(k, 0) - expected.get(k, 0)) ** 2
               for k in actual.keys() | expected.keys())


def observed_coordinates(vector, degree):
    return {k: value for k, value in vector.items() if k <= degree}


def main():
    degree = 7
    print('n | exact scalar checks passed | full squared adjoint error on e_0 | squared operator norm')
    for n in (8, 16, 64, 256):
        passed = 0
        for j in range(degree + 1):
            vector = basis(j)
            assert squared_error(apply_operator(n, vector), vector) == 0
            observed = observed_coordinates(apply_operator(n, vector, adjoint=True), degree)
            for k in range(degree + 1):
                assert observed.get(k, 0) == int(j == k)
                passed += 1
        dual_error = squared_error(apply_operator(n, basis(0), adjoint=True), basis(0))
        witness = {0: 1, n: 1}
        image = apply_operator(n, witness)
        input_squared = sum(value ** 2 for value in witness.values())
        output_squared = sum(value ** 2 for value in image.values())
        assert passed == 64 and dual_error == 1
        assert output_squared == 2 * input_squared
        print(f'{n} | {passed} | {dual_error} | {output_squared // input_squared}')
    print('For every n above any fixed cutoff, the tested adjoint block is exactly the identity.')
    print('The first n output coordinates give rank n. The inequality |x_0 + x_n|^2 <= 2(|x_0|^2 + |x_n|^2) gives the matching uniform squared norm upper bound of 2.')
    print('On every polynomial, the primal error is eventually zero. Density and the uniform norm bound imply strong primal convergence on H^2.')
    print('For every n, the full adjoint error on the fixed vector e_0 equals e_n and has norm 1.')


if __name__ == '__main__':
    main()
