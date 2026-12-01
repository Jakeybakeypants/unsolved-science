from math import lcm


def main():
    tested_orders = range(1, 9)
    exponent = lcm(*tested_orders)
    total = 0
    matches = 0
    for order in tested_orders:
        for element in range(order):
            candidate = (exponent * element) % order
            expected = 0
            total += 1
            matches += candidate == expected

    witness_order = 11
    witness_element = 1
    candidate_at_witness = (exponent * witness_element) % witness_order
    infinite_cyclic_value = exponent * witness_element

    assert exponent == 840
    assert matches == total == 36
    assert candidate_at_witness == 4
    assert infinite_cyclic_value == 840

    print(f'Candidate identity: x^{exponent} = e')
    print(f'Exact checks across cyclic groups of orders 1 through 8: {matches}/{total} pass')
    print(f'Cyclic group of order {witness_order}, generator {witness_element}: {candidate_at_witness} instead of 0')
    print(f'Infinite cyclic group, generator {witness_element}: {infinite_cyclic_value} instead of 0')


if __name__ == '__main__':
    main()
