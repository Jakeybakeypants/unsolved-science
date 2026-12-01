from fractions import Fraction


def energy(bits, no_case):
    forbidden = 0 if no_case else 3
    return bits.bit_count() + int((bits & 3) == forbidden)


def block_minimum(n, no_case):
    assert n >= 2
    # Bits outside the first pair affect only their own nonnegative terms.
    result = min(energy(bits, no_case) for bits in range(4))
    if n <= 12:
        assert result == min(energy(bits, no_case) for bits in range(1 << n))
    return result


relative_target = Fraction(1, 10)
for n in (4, 12, 64, 1024):
    copies = n
    block_terms = n + 1
    block_yes = block_minimum(n, False)
    block_no = block_minimum(n, True)
    # On disjoint registers all minima can be attained simultaneously.
    yes_energy = copies * block_yes
    no_energy = copies * block_no
    term_count = copies * block_terms
    raw_gap = no_energy - yes_energy
    relative_gap = Fraction(raw_gap, term_count)
    assert (block_yes, block_no) == (0, 1)
    assert raw_gap == n
    assert relative_gap == Fraction(block_no - block_yes, block_terms)
    assert (relative_gap < relative_target) == (n + 1 > 10)
    print(f'n={n:4d}  terms={term_count:7d}  exact YES/NO energies={yes_energy}/{no_energy}  '
          f'raw gap={raw_gap:4d}  normalized gap={relative_gap}  '
          f'normalized gap >= {relative_target}: {relative_gap >= relative_target}')

print('The raw promise gap grows without bound, while the normalized gap tends to zero.')
