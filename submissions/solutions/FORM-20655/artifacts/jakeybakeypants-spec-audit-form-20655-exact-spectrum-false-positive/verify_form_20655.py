from itertools import permutations, product


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def spectrum_polynomial(spectrum):
    result = [1]
    for eigenvalue in spectrum:
        result = multiply(result, [-eigenvalue, 1])
    return result


def matrix_polynomial(matrix):
    n = len(matrix)
    result = [0] * (n + 1)
    for permutation in permutations(range(n)):
        inversions = sum(permutation[i] > permutation[j]
                         for i in range(n) for j in range(i + 1, n))
        term = [(-1) ** inversions]
        for i, j in enumerate(permutation):
            term = multiply(term, [-matrix[i][j], 1] if i == j else [-matrix[i][j]])
        for degree, coefficient in enumerate(term):
            result[degree] += coefficient
    return result


def check_spectrum(label, spectrum, matrix):
    expected = spectrum_polynomial(spectrum)
    actual = matrix_polynomial(matrix)
    negative_entries = sum(entry < 0 for row in matrix for entry in row)
    assert actual == expected
    print(f'{label}: exact characteristic polynomial match, coefficients {actual} in ascending order, negative entries {negative_entries}')
    return negative_entries


def main():
    control_spectrum = (3, 3, 0, -3, -3)
    control_matrix = [[0, 3, 0, 0, 0], [3, 0, 0, 0, 0],
                      [0, 0, 0, 3, 0], [0, 0, 3, 0, 0], [0, 0, 0, 0, 0]]
    assert check_spectrum('Realizable control', control_spectrum, control_matrix) == 0

    spectrum = (3, 3, -2, -2, -2)
    signed_matrix = [[value if i == j else 0 for j in range(5)]
                     for i, value in enumerate(spectrum)]
    assert check_spectrum('Impossible target', spectrum, signed_matrix) == 3
    power_sums = [sum(value ** k for value in spectrum) for k in range(1, 33)]
    assert min(power_sums) == 0
    print(f'Impossible target power sums for k=1 through 4: {power_sums[:4]}')
    print('All positive-order power sums are nonnegative: even orders are positive, order 1 is zero, and odd k >= 3 satisfy (3/2)^k >= 27/8 > 3/2.')

    # In Frobenius block form, every irreducible diagonal block has its
    # nonnegative Perron root as a simple eigenvalue. The two copies of 3
    # therefore require exactly two blocks, each with one copy of 3.
    # Enumerate the exact block traces for every allocation of the other roots.
    negative_roots = [value for value in spectrum if value < 0]
    trace_pairs = sorted({(3 + sum(value for value, first in zip(negative_roots, assignment) if first),
                           3 + sum(value for value, first in zip(negative_roots, assignment) if not first))
                          for assignment in product((False, True), repeat=len(negative_roots))})
    feasible_pairs = sum(left >= 0 and right >= 0 for left, right in trace_pairs)
    assert len(trace_pairs) == 4 and feasible_pairs == 0
    print(f'Ordered Perron block trace pairs: {trace_pairs}')
    print(f'Pairs with both traces nonnegative: {feasible_pairs}/{len(trace_pairs)}')
    print('No entrywise nonnegative matrix realizes the impossible target.')


if __name__ == '__main__':
    main()
