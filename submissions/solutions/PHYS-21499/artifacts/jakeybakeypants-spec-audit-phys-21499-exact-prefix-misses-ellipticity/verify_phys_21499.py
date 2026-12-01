from math import comb


def multiply(left, right, limit):
    product = {}
    for (n, r), a in left.items():
        for (j, s), b in right.items():
            if n + j <= limit:
                key = (n + j, r + s)
                product[key] = product.get(key, 0) + a * b
    return {key: value for key, value in product.items() if value}


def jacobi_form_coefficients(limit):
    # E4 times the square of the standard weight -2, index 1 weak Jacobi form.
    seed = {(0, -1): 1, (0, 0): -2, (0, 1): 1}
    series = multiply(seed, seed, limit)
    for j in range(1, limit + 1):
        for sign in (-1, 1):
            numerator = {(j * k, sign * k): (-1) ** k * comb(4, k)
                         for k in range(5)}
            series = multiply(series, numerator, limit)
        denominator = {(j * k, 0): comb(k + 7, 7)
                       for k in range(limit // j + 1)}
        series = multiply(series, denominator, limit)
    eisenstein = {(0, 0): 1}
    for n in range(1, limit + 1):
        eisenstein[n, 0] = 240 * sum(d ** 3 for d in range(1, n + 1) if n % d == 0)
    return multiply(series, eisenstein, limit)


def main():
    index = 2
    shift = 2
    partner = (index * shift ** 2, 2 * index * shift)
    cutoff = partner[0] - 1
    reference = jacobi_form_coefficients(partner[0])
    # The full candidate is the reference form plus 7 q^8 y^8.
    candidate = reference.copy()
    candidate[partner] = candidate.get(partner, 0) + 7
    prefix_keys = {key for key in reference.keys() | candidate.keys() if key[0] <= cutoff}
    max_error = max(abs(reference.get(key, 0) - candidate.get(key, 0)) for key in prefix_keys)
    reference_residual = reference[partner] - reference[0, 0]
    candidate_residual = candidate[partner] - candidate[0, 0]
    assert max_error == 0
    assert reference[0, 0] == reference[partner] == 6
    assert reference_residual == 0 and candidate_residual == 7
    print(f'All Fourier coefficients through q^{cutoff} agree exactly. Maximum error: {max_error}.')
    print(f'Index {index} elliptic translation requires c{partner} = c(0, 0).')
    print(f'Reference coefficients: {reference[partner]} and {reference[0, 0]}. Residual: {reference_residual}.')
    print(f'Candidate coefficients: {candidate[partner]} and {candidate[0, 0]}. Residual: {candidate_residual}.')


if __name__ == '__main__':
    main()
