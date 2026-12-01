from math import lcm


def power_representative(exponent, first_repeated_power, period):
    if exponent < first_repeated_power:
        return exponent
    return first_repeated_power + (exponent - first_repeated_power) % period


def main():
    order_cap = 8
    offset = lcm(*range(1, order_cap + 1))
    right_exponent = order_cap + offset

    # Powers in an n-element semigroup repeat among the first n + 1 powers.
    # Their first periodic power and period satisfy start + period - 1 <= n.
    # Checking every such pair covers every element of every table up to the cap.
    checked = 0
    for start in range(1, order_cap + 1):
        for period in range(1, order_cap - start + 2):
            left = power_representative(order_cap, start, period)
            right = power_representative(right_exponent, start, period)
            assert left == right
            checked += 1
    assert checked == 36
    print(f'Exact bounded check: {checked} of {checked} power-orbit types pass x^{order_cap} = x^{right_exponent}.')
    print(f'These types cover every semigroup of order at most {order_cap}.')

    group_order = 11
    elements = range(group_order)
    table = [[(a + b) % group_order for b in elements] for a in elements]
    associative = sum(
        table[table[a][b]][c] == table[a][table[b][c]]
        for a in elements for b in elements for c in elements
    )
    regular = sum(
        any(table[table[a][b]][a] == a for b in elements)
        for a in elements
    )
    assert associative == group_order ** 3
    assert regular == group_order

    def power(element, exponent):
        result = element
        for _ in range(exponent - 1):
            result = table[result][element]
        return result

    failures = [
        (a, power(a, order_cap), power(a, right_exponent)) for a in elements
        if power(a, order_cap) != power(a, right_exponent)
    ]
    assert len(failures) == 10
    assert failures[0] == (1, 8, 1)
    print(f'Order-{group_order} table: {associative} associative triples, {regular} regular elements.')
    print(f'The identity fails on {len(failures)} of {group_order} elements. At x=1, the two powers are 8 and 1.')


if __name__ == '__main__':
    main()
