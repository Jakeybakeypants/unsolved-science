from math import lcm


def main():
    cutoff = 32
    exponent = lcm(*range(1, cutoff + 1))
    # Every element of a completely regular semigroup belongs to a group.
    # In a semigroup of size at most cutoff, its order is at most cutoff.
    checked_orders = [order for order in range(1, cutoff + 1) if exponent % order == 0]
    assert len(checked_orders) == cutoff
    print(f'Exponent M = {exponent}')
    print(f'Exact bounded check: M is divisible by all {len(checked_orders)} possible element orders.')
    print(f'Every M-th power is idempotent for every completely regular semigroup of size at most {cutoff}.')
    print('Every congruence kernel therefore contains every M-th power in that scope.')

    # The additive cyclic group is completely regular. The kernel of its
    # equality congruence consists exactly of its idempotents.
    modulus = 37
    group = range(modulus)
    equality_kernel = {x for x in group if (x + x) % modulus == x}
    powers = [(exponent * x) % modulus for x in group]
    covered = sum(power in equality_kernel for power in powers)
    assert equality_kernel == {0}
    assert len(set(powers)) == modulus
    assert powers[1] not in equality_kernel
    assert covered == 1
    print(f'Exact counterexample: cyclic group C_{modulus}, with equality congruence.')
    print(f'Generator raised to M is residue {powers[1]}; the equality kernel is {sorted(equality_kernel)}.')
    print(f'Kernel membership holds for {covered}/{modulus} elements; it fails for {modulus - covered}/{modulus}.')


if __name__ == '__main__':
    main()
