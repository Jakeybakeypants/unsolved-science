from fractions import Fraction
from math import prod


def main():
    nodes = tuple(Fraction(i, 64) for i in range(65))
    witness = Fraction(1, 128)
    normalization = prod(witness - node for node in nodes)
    assert normalization != 0

    def candidate(x):
        return prod(x - node for node in nodes) / normalization

    def zero(x):
        return Fraction(0)

    def exact_check(function):
        return sum(function(node) == 0 for node in nodes)

    zero_matches = exact_check(zero)
    candidate_matches = exact_check(candidate)
    assert zero_matches == candidate_matches == len(nodes)
    error = abs(candidate(witness) - zero(witness))
    assert error == 1
    print(f'Exact zero checks: reference {zero_matches}/{len(nodes)}, candidate {candidate_matches}/{len(nodes)}')
    print(f'At x={witness}: reference={zero(witness)}, candidate={candidate(witness)}, absolute error={error}')
    print(f'The candidate has degree {len(nodes)} and sup-norm error at least {error} on [0, 1].')


if __name__ == '__main__':
    main()
