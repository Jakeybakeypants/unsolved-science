from fractions import Fraction


def point(index):
    return Fraction(0) if index == 0 else Fraction(1, index)


def in_neighborhood(index, cutoff):
    # U_k = S intersect (-1/k, 1/k), where S = {0} union {1/n : n >= 1}.
    return abs(point(index)) < Fraction(1, cutoff)


def finite_open_masks(indices):
    # Positive points are isolated. The neighborhood U_k misses every
    # positive point in the sample when k is at least its largest index.
    cutoff = max(1, *indices)
    masks = set()
    for mask in range(1 << len(indices)):
        include_zero = 0 in indices and bool(mask & (1 << indices.index(0)))
        isolated = {
            index for bit, index in enumerate(indices)
            if index > 0 and mask & (1 << bit)
        }
        observed = sum(
            1 << bit for bit, index in enumerate(indices)
            if index in isolated or (include_zero and in_neighborhood(index, cutoff))
        )
        masks.add(observed)
    return masks


for size in (4, 8, 12):
    indices = (0,) + tuple(2 ** bit for bit in range(size - 1))
    exact_masks = finite_open_masks(indices)
    assert exact_masks == set(range(1 << size))
    print(f'{size} sampled points: all {len(exact_masks)} open subsets match the discrete topology')

for cutoff in (1, 10, 1000, 10 ** 12):
    witness = cutoff + 1
    # U_k is decreasing, so this point survives all of U_1 through U_cutoff.
    assert point(witness) > 0 and in_neighborhood(witness, cutoff)
    assert not in_neighborhood(witness, witness)
    assert in_neighborhood(0, cutoff) and in_neighborhood(0, witness)
    print(f'First {cutoff} neighborhoods contain {point(witness)}, which U_{witness} excludes')

# For every n >= 1, U_n excludes 1/n, so the full intersection is {0}.
# Every basic neighborhood U_k of 0 contains 1/(k+1), so {0} is not open.
# The discrete topology on the same set makes every intersection open.
print('Every finite subspace agrees in both models. Whole-space P-space truth differs: discrete=True, usual=False.')
