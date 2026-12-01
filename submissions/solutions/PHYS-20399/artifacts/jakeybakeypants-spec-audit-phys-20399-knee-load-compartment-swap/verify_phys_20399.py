from math import sqrt


def rmse(reference, prediction):
    return sqrt(sum((a - b) ** 2 for a, b in zip(reference, prediction)) / len(reference))


def main():
    # Synthetic loaded-stance window, with forces in newtons.
    total = [1000 + 40 * min(i, 100 - i) for i in range(101)]
    medial = [7 * force // 10 for force in total]
    lateral = [3 * force // 10 for force in total]
    swapped_medial, swapped_lateral = lateral, medial
    reference_total = [m + l for m, l in zip(medial, lateral)]
    predicted_total = [m + l for m, l in zip(swapped_medial, swapped_lateral)]
    total_error = rmse(reference_total, predicted_total)
    medial_error = rmse(medial, swapped_medial)
    lateral_error = rmse(lateral, swapped_lateral)

    # Toy two-contact geometry with signed moment arms of 25 mm.
    reference_moment = [0.025 * (m - l) for m, l in zip(medial, lateral)]
    predicted_moment = [0.025 * (m - l) for m, l in zip(swapped_medial, swapped_lateral)]
    peak_moment_error = max(abs(a - b) for a, b in zip(reference_moment, predicted_moment))
    assert reference_total == predicted_total == total
    assert min(medial + lateral) > 0
    assert all(m > l for m, l in zip(medial, lateral))
    assert all(m < l for m, l in zip(swapped_medial, swapped_lateral))
    assert medial_error == lateral_error and medial_error > 800
    assert peak_moment_error == 60
    print(f'Total-force RMSE: {total_error:.1f} N (identical at all {len(total)} samples)')
    print(f'Compartment RMSE: medial {medial_error:.1f} N, lateral {lateral_error:.1f} N')
    print(f'Peak absolute compartment error: {max(abs(m - l) for m, l in zip(medial, lateral))} N')
    print(f'Peak absolute contact-moment error: {peak_moment_error:.1f} N m')
    print('The swapped prediction reverses the dominant compartment at every sample.')


if __name__ == '__main__':
    main()
