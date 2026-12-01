from collections import Counter


def signed_pair_counts(positions):
    return Counter(right - left for left in positions for right in positions)


def main():
    motif_a = (0, 1, 4, 10, 12, 17)
    motif_b = (0, 1, 8, 11, 13, 17)
    assert motif_a != motif_b
    assert motif_a != tuple(17 - x for x in reversed(motif_b))
    assert signed_pair_counts(motif_a) == signed_pair_counts(motif_b)

    word = 'L'
    for _ in range(8):
        word = ''.join('LS' if letter == 'L' else 'L' for letter in word)
    centers = [0]
    for letter in word:
        centers.append(centers[-1] + (49 if letter == 'L' else 30))

    positions_a = {center + offset for center in centers for offset in motif_a}
    positions_b = {center + offset for center in centers for offset in motif_b}
    assert len(positions_a) == len(positions_b) == 6 * len(centers)
    pairs_a = signed_pair_counts(positions_a)
    pairs_b = signed_pair_counts(positions_b)
    max_pair_error = max(abs(pairs_a[d] - pairs_b[d]) for d in pairs_a.keys() | pairs_b.keys())
    assert max_pair_error == 0

    # Count triples of occupied moment sites with offsets 0, 1, and 4.
    triples_a = sum(x + 1 in positions_a and x + 4 in positions_a for x in positions_a)
    triples_b = sum(x + 1 in positions_b and x + 4 in positions_b for x in positions_b)
    assert triples_a == len(centers) and triples_b == 0
    print(f'Motif centers per model: {len(centers)}')
    print(f'Equal collinear moments per model: {len(positions_a)}')
    print(f'Maximum absolute signed pair-count difference: {max_pair_error}')
    print('Ideal elastic magnetic intensity difference: exactly zero at every wavevector')
    print(f'Occupied triples at offsets (0, 1, 4): model A = {triples_a}, model B = {triples_b}')


if __name__ == '__main__':
    main()
