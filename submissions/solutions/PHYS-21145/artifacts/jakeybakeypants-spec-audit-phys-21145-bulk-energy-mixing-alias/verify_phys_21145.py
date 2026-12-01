def main():
    nz, nx = 8, 64
    mid = nz // 2
    z = [(j + 0.5) / nz for j in range(nz)]
    initial = [[-1.0 if j < mid else 1.0] * nx for j in range(nz)]
    reference = [row.copy() for row in initial]
    candidate = [row.copy() for row in initial]
    # One conservative vertical diffusion step with no boundary flux.
    for j in range(nz):
        for i in range(nx):
            here = initial[j][i]
            below = initial[max(j - 1, 0)][i]
            above = initial[min(j + 1, nz - 1)][i]
            reference[j][i] = here + 0.25 * (below - 2 * here + above)
    # Swap equal-volume parcels, changing no parcel buoyancy value.
    for i in range(nx // 4):
        candidate[mid - 1][i], candidate[mid][i] = candidate[mid][i], candidate[mid - 1][i]

    def profile(field):
        return [sum(row) / nx for row in field]

    def bulk_pe(field):
        return -sum(height * b for height, b in zip(z, profile(field))) / nz

    def parcels(field):
        return sorted(b for row in field for b in row)

    def background_pe(field):
        ranked = parcels(field)
        return -sum(z[k // nx] * b for k, b in enumerate(ranked)) / (nx * nz)

    bulk_target = bulk_pe(reference) - bulk_pe(initial)
    bulk_candidate = bulk_pe(candidate) - bulk_pe(initial)
    baseline_error = abs(bulk_target)
    candidate_error = abs(bulk_candidate - bulk_target)
    reference_mix = background_pe(reference) - background_pe(initial)
    candidate_mix = background_pe(candidate) - background_pe(initial)
    assert profile(candidate) == profile(reference)
    assert parcels(candidate) == parcels(initial)
    assert candidate_error == 0.0 < baseline_error
    assert reference_mix == bulk_target == 1 / 128
    assert candidate_mix == 0.0
    print('Identical final horizontal-mean profiles:', profile(candidate))
    print(f'Bulk PE rise: reference={bulk_target:.7f}, parcel swap={bulk_candidate:.7f}')
    print(f'Bulk PE absolute error: persistence={baseline_error:.7f}, parcel swap={candidate_error:.7f}')
    print(f'Sorted background PE rise: reference={reference_mix:.7f}, parcel swap={candidate_mix:.7f}')
    print(f'Irreversible mixing relative error: {abs(candidate_mix - reference_mix) / reference_mix:.0%}')


if __name__ == '__main__':
    main()
