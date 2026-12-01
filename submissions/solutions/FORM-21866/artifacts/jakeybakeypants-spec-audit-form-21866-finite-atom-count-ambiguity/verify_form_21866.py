from fractions import Fraction


def embed(mask):
    return (mask, mask)


def intersect(left, right):
    return (left[0] & right[0], left[1] & right[1])


def unite(left, right):
    return (left[0] | right[0], left[1] | right[1])


def weight(pair, cells):
    return Fraction(pair[0].bit_count() + pair[1].bit_count(), 2 * cells)


def main():
    # A consists of finite unions of binary cylinders of arbitrary depth.
    # B is the product of A with the power set of the depth-three cells.
    # At the cutoff, both coordinates can be represented by integer masks.
    depth = 3
    cells = 1 << depth
    size = 1 << cells
    full = size - 1
    embedded = [embed(mask) for mask in range(size)]
    for mask, pair in enumerate(embedded):
        assert weight(pair, cells) == Fraction(mask.bit_count(), cells)
        assert (full ^ pair[0], full ^ pair[1]) == embedded[full ^ mask]
        for other, other_pair in enumerate(embedded):
            assert intersect(pair, other_pair) == embedded[mask & other]
            assert unite(pair, other_pair) == embedded[mask | other]

    # Any nonempty clopen set has a cylinder that can be split again.
    # The formula below demonstrates the split on every nonzero cutoff mask.
    for mask in range(1, size):
        refined = sum(3 << (2 * i) for i in range(cells) if mask & (1 << i))
        first_bit = (mask & -mask).bit_length() - 1
        child = 1 << (2 * first_bit)
        assert child & refined == child and 0 < child < refined

    # In B, a zero clopen coordinate leaves only subsets of the finite
    # coordinate. Its singletons are minimal. Every pair with a nonzero
    # clopen coordinate admits a proper nonzero clopen part by refinement.
    atoms = [(0, 1 << i) for i in range(cells)]
    assert all(atom not in embedded for atom in atoms)
    for i, atom in enumerate(atoms):
        assert intersect(atom, embedded[1 << i]) == atom
        assert weight(atom, cells) == Fraction(1, 2 * cells)
        below = [part for part in range(size) if part & atom[1] == part]
        assert below == [0, atom[1]]

    print(f'Identical exact weights and complements on {size} elements')
    print(f'Identical union and intersection on {size ** 2} ordered pairs')
    print(f'Atoms in the two full algebras = 0 and {len(atoms)}')
    print(f'Exact weight of each atom in the product algebra = {weight(atoms[0], cells)}')


if __name__ == '__main__':
    main()
