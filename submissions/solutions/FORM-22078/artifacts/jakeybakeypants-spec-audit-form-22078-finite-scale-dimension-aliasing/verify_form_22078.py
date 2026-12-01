from fractions import Fraction


def occupied_voxels(fine_side, transverse_centers):
    transverse_bins = {int(center * fine_side) for center in transverse_centers}
    return fine_side * len(transverse_bins) ** 2


def main():
    max_checked_level = 6
    grid_side = 2 ** max_checked_level
    centers = [Fraction(2 * i + 1, 2 * grid_side) for i in range(grid_side)]
    print('Dyadic level | segment-union voxels | solid-cube voxels')
    for level in range(max_checked_level + 1):
        side = 2 ** level
        segment_count = occupied_voxels(side, centers)
        cube_count = side ** 3
        assert segment_count == cube_count
        print(f'{level:12} | {segment_count:20} | {cube_count:17}')
    fine_side = grid_side * 1024
    fine_count = occupied_voxels(fine_side, centers)
    ratio = Fraction(fine_count, fine_side ** 3)
    assert ratio == Fraction(1, 2 ** 20)
    assert occupied_voxels(2 * fine_side, centers) == 2 * fine_count
    print(f'Fine-scale occupancy: {fine_count} versus {fine_side ** 3}, ratio {ratio}')
    print(f'The witness is a union of {grid_side ** 2} unit segments.')
    print('Its fine-scale count is grid_side squared times fine_side, giving box dimension 1. The cube has box dimension 3.')


main()
