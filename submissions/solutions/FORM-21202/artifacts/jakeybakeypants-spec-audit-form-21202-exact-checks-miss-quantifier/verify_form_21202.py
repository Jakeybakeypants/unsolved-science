from math import lcm


def main():
    bound = 64
    exponent = lcm(*range(1, bound + 1))
    # By Lagrange, every element order divides its group order.
    # Divisibility by each group order certifies the identity on the whole bounded class.
    certified_orders = sum(exponent % order == 0 for order in range(1, bound + 1))
    assert certified_orders == bound

    # In the additive cyclic group of order 67, the identity tested is M*x = 0.
    witness_order = 67
    generator = 1
    residue = (exponent * generator) % witness_order
    assert witness_order > bound and residue != 0

    print(f'Identity under test in multiplicative notation: x^M = 1, M = {exponent}')
    print(f'Group orders certified exactly: {certified_orders}/{bound}')
    print(f'Every finite group of order at most {bound} satisfies the identity by Lagrange.')
    print(f'Counterexample in C_{witness_order}: M * {generator} mod {witness_order} = {residue}, expected 0.')


if __name__ == '__main__':
    main()
