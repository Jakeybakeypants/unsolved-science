from fractions import Fraction
from itertools import product


def multiply(x, y):
    return x * y


def candidate(x, y):
    return x * y * (1 + (1 - x) * (1 - y))


def associativity_sides(op, x, y, z):
    return op(op(x, y), z), op(x, op(y, z))


def main():
    endpoints = (Fraction(0), Fraction(1))
    pairs = list(product(endpoints, repeat=2))
    triples = list(product(endpoints, repeat=3))
    table_matches = sum(candidate(x, y) == multiply(x, y) for x, y in pairs)
    associative_triples = sum(
        left == right
        for left, right in (associativity_sides(candidate, *triple) for triple in triples)
    )
    assert table_matches == len(pairs) == 4
    assert associative_triples == len(triples) == 8

    witness = (Fraction(1, 2), Fraction(1, 2), Fraction(1, 4))
    reference_left, reference_right = associativity_sides(multiply, *witness)
    left, right = associativity_sides(candidate, *witness)
    assert reference_left == reference_right
    assert left != right

    print(f'Exact endpoint operation table matches: {table_matches}/{len(pairs)}')
    print(f'Exact endpoint associativity checks passed: {associative_triples}/{len(triples)}')
    print('Interior witness: (1/2, 1/2, 1/4)')
    print(f'Reference associativity sides: {reference_left} and {reference_right}')
    print(f'Candidate associativity sides: {left} and {right}')
    print(f'Exact absolute associativity defect: {abs(left - right)}')


if __name__ == '__main__':
    main()
