from math import comb, prod


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return result


def jet(poly, point, order):
    return sum(poly[k] * comb(k, order) * point ** (k - order)
               for k in range(order, len(poly)))


def main():
    samples = (-2, 0, 2)
    max_order = 8
    candidate_bound = 2
    witness = 1
    multiplicity = 5
    q = [1]
    for point in samples:
        for _ in range(max_order + 1):
            q = multiply(q, [-point, 1])
    c = jet(q, witness, 0)
    base = [-value for value in q]
    base[0] += c
    constant = [c ** multiplicity]
    counterexample = [1]
    for _ in range(multiplicity):
        counterexample = multiply(counterexample, base)

    assert c != 0
    for point in samples:
        for order in range(max_order + 1):
            assert jet(constant, point, order) == jet(counterexample, point, order)
    witness_jet = [jet(counterexample, witness, order)
                   for order in range(multiplicity + 1)]
    assert candidate_bound < multiplicity
    assert max(map(abs, witness_jet[:multiplicity])) == 0
    assert witness_jet[multiplicity] != 0
    print(f'Exactly matching normalized derivatives: {len(samples) * (max_order + 1)}')
    print(f'Constant function directional index: 0')
    print(f'Proposed index bound: {candidate_bound}')
    print(f'Counterexample normalized derivatives at z={witness}: {witness_jet}')
    print(f'Counterexample directional index is at least {multiplicity}')


if __name__ == '__main__':
    main()
