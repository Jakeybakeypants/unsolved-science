from itertools import product
from math import exp


WIDTH = 10
DEPTH = 20
VOXEL_DEPTH_CM = 1.0
WATER_ATTENUATION_PER_CM = 0.07
RAYS = tuple(product(range(WIDTH), repeat=2))


def mean_absolute_error(reference, prediction):
    total = sum(abs(reference[point] - prediction[point]) for point in reference)
    return total / len(reference)


def transmission(volume, ray):
    x, y = ray
    equivalent_water_depth = VOXEL_DEPTH_CM * sum(
        1 + volume[x, y, z] / 1000 for z in range(DEPTH)
    )
    return exp(-WATER_ATTENUATION_PER_CM * equivalent_water_depth)


def worst_relative_transmission_error(reference, prediction):
    return max(
        abs(transmission(prediction, ray) / transmission(reference, ray) - 1)
        for ray in RAYS
    )


def main():
    reference = {
        (x, y, z): 500 if x in (4, 5) and y in (4, 5) and 5 <= z < 15 else 0
        for x, y in RAYS
        for z in range(DEPTH)
    }
    baseline = {point: hu + 20 for point, hu in reference.items()}
    candidate = dict.fromkeys(reference, 0)

    baseline_mae = mean_absolute_error(reference, baseline)
    candidate_mae = mean_absolute_error(reference, candidate)
    baseline_error = worst_relative_transmission_error(reference, baseline)
    candidate_error = worst_relative_transmission_error(reference, candidate)
    dense_fraction = sum(hu == 500 for hu in reference.values()) / len(reference)

    assert dense_fraction == 0.02
    assert candidate_mae == 10 < baseline_mae == 20
    assert baseline_error < 0.03 and candidate_error > 0.40

    print('Deterministic phantom and illustrative baseline')
    print(f'Dense voxels erased by the all-water candidate: {dense_fraction:.1%}')
    print(f'Global MAE: baseline {baseline_mae:.1f} HU, candidate {candidate_mae:.1f} HU')
    print(f'Worst relative primary transmission error: baseline {baseline_error:.2%}, candidate {candidate_error:.2%}')
    print('Global MAE rewards the candidate that erases the dense structure.')


if __name__ == '__main__':
    main()
