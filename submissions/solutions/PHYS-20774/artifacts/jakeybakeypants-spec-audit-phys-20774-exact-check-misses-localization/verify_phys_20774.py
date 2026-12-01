from fractions import Fraction as Q

N = 8
DX = Q(1, N)
THRESHOLD = Q(3)


def solve(rho):
    # Solve the dimensionless discrete Poisson equation on a grounded slab.
    offsets = [Q(0)]
    for charge in rho:
        offsets.append(offsets[-1] + DX * charge)
    mean = sum(offsets) / N
    field = [value - mean for value in offsets]
    potential = [Q(0)]
    for value in field:
        potential.append(potential[-1] - DX * value)
    return potential, field


def measure(rho, potential, field):
    residual = max(abs((2 * potential[j] - potential[j - 1] - potential[j + 1]) / DX**2 - rho[j - 1]) for j in range(1, N))
    mask = tuple(abs(value) > THRESHOLD for value in field)
    locations = tuple((Q(i) + Q(1, 2)) * DX for i, active in enumerate(mask) if active)
    metrics = (residual, potential[0], potential[-1], DX * sum(rho), DX * sum(value**2 for value in field) / 2, tuple(sorted(abs(value) for value in field)), sum(mask))
    return metrics, mask, locations


def main():
    reference_charge = (32, -24, 0, -24, 0, 0, 16)
    candidate_charge = tuple(reversed(reference_charge))
    ref, ref_mask, ref_locations = measure(reference_charge, *solve(reference_charge))
    cand, cand_mask, cand_locations = measure(candidate_charge, *solve(candidate_charge))
    assert ref == cand
    assert cand[:5] == (0, 0, 0, 0, Q(15, 8))
    assert cand[-1] == 1
    assert ref_locations == (Q(3, 16),) and cand_locations == (Q(13, 16),)
    intersection = sum(a and b for a, b in zip(ref_mask, cand_mask))
    union = sum(a or b for a, b in zip(ref_mask, cand_mask))
    iou = Q(intersection, union)
    displacement = abs(ref_locations[0] - cand_locations[0])
    assert iou == 0 and displacement == Q(5, 8)
    print('Exact aggregate comparison: PASS')
    print('Both: residual=0, grounded endpoint values=0, net charge=0, field energy=15/8')
    print('Both: identical absolute-field histograms, one active cell')
    print(f'Active-cell centers: reference={ref_locations[0]}, candidate={cand_locations[0]}')
    print(f'Exact spatial comparison: FAIL; mask IoU={iou}; displacement={displacement} of slab length')
    print('Specification counterexample, not a run of the pending adapter or a physical lightning validation.')


if __name__ == '__main__':
    main()
