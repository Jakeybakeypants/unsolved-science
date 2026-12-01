from math import isclose, pi
from statistics import mean

SIDE = 1000
DIAMETER = 10
N = 10
THICKNESS = 2 * DIAMETER


def web(pitch):
    # Two orthogonal layers of circular fibers on a periodic square.
    # The layers are one fiber diameter apart in height.
    centers = [10 + i * pitch for i in range(N)]
    next_centers = centers[1:] + [centers[0] + SIDE]
    gaps = [b - a - DIAMETER for a, b in zip(centers, next_centers)]
    assert min(gaps) > 0
    # A straight normal ray is unobstructed only in a gap of both layers.
    areas = [x * y for x in gaps for y in gaps]
    open_area = sum(areas)
    length = 2 * N * SIDE
    solid_volume = length * pi * (DIAMETER / 2) ** 2
    return {
        'fiber_count': (N, N),
        'fiber_length_um': length,
        'fiber_diameter_um': DIAMETER,
        'thickness_um': THICKNESS,
        'solid_volume_per_area_um': solid_volume / SIDE ** 2,
        'bulk_porosity': 1 - solid_volume / (SIDE ** 2 * THICKNESS),
        'projected_open_fraction': open_area / SIDE ** 2,
        'pore_count': len(areas),
        'mean_pore_area_um2': mean(areas),
        'largest_pore_area_um2': max(areas),
        'largest_inscribed_diameter_um': max(gaps),
        'largest_pore_share_of_open_area': max(areas) / open_area,
    }


uniform, clustered = web(100), web(20)
keys = list(uniform)
for key in keys[:-3]:
    assert uniform[key] == clustered[key]
    print(f'MATCH {key}: {uniform[key]}')
for key in keys[-3:]:
    print(f'DIFF {key}: uniform={uniform[key]}, clustered={clustered[key]}')
assert clustered['largest_inscribed_diameter_um'] == 9 * uniform['largest_inscribed_diameter_um']
assert clustered['largest_pore_area_um2'] == 81 * uniform['largest_pore_area_um2']
assert isclose(clustered['largest_pore_share_of_open_area'], 0.81)
print('Identical aggregate scores; 9x largest opening diameter and 81x largest pore area.')
