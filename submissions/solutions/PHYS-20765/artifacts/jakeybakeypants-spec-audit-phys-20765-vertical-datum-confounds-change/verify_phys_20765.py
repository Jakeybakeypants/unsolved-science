from math import sqrt


def rmse_cm(predicted, reference):
    return sqrt(sum((p - r) ** 2 for p, r in zip(predicted, reference, strict=True)) / len(reference))


def main():
    baseline_cm = [10000 + 3 * cell for cell in range(100)]
    cell_area_m2 = 10
    cases = [(20, 0), (0, 20)]
    surveys = [
        [z + change + offset for z in baseline_cm]
        for change, offset in cases
    ]
    assert surveys[0] == surveys[1]
    estimate_cm = [after - before for before, after in zip(baseline_cm, surveys[0], strict=True)]
    print('The baseline and follow-up elevation grids are identical across both worlds.')
    for (change_cm, offset_cm), followup_cm in zip(cases, surveys, strict=True):
        survey_reference_cm = [after - before for before, after in zip(baseline_cm, followup_cm, strict=True)]
        survey_rmse = rmse_cm(estimate_cm, survey_reference_cm)
        physical_rmse = rmse_cm(estimate_cm, [change_cm] * len(baseline_cm))
        volume_error = abs(sum(estimate_cm) - change_cm * len(baseline_cm)) * cell_area_m2 / 100
        assert survey_rmse == 0
        assert physical_rmse == offset_cm
        assert volume_error == 10 * offset_cm
        print(f'True change {change_cm} cm, datum shift {offset_cm} cm, survey RMSE {survey_rmse:.1f} cm, physical RMSE {physical_rmse:.1f} cm, volume error {volume_error:.1f} m^3')

    change_a, change_b = (change for change, offset in cases)
    worst_case_bound = abs(change_a - change_b) / 2
    assert worst_case_bound == 10
    print(f'Triangle-inequality lower bound on worst-case physical RMSE from these grids alone = {worst_case_bound:.1f} cm')

    stable_control_before_cm = 12000
    for change_cm, offset_cm in cases:
        stable_control_after_cm = stable_control_before_cm + offset_cm
        measured_offset_cm = stable_control_after_cm - stable_control_before_cm
        corrected_cm = [value - measured_offset_cm for value in estimate_cm]
        assert rmse_cm(corrected_cm, [change_cm] * len(baseline_cm)) == 0
    print('A stable control recovers both ground truths in the noiseless constant-offset model.')


if __name__ == '__main__':
    main()
