from fractions import Fraction
from statistics import mean


def mean_change(rows, baseline_index, followup_index, arm):
    return mean(
        Fraction(row[followup_index] - row[baseline_index])
        for row in rows
        if row[0] == arm
    )


def difference_in_change(rows, baseline_index, followup_index):
    return (
        mean_change(rows, baseline_index, followup_index, 'treatment')
        - mean_change(rows, baseline_index, followup_index, 'control')
    )


def make_world(treatment_visual_change):
    rows = []
    for arm in ('control', 'treatment'):
        for index in range(40):
            baseline_thickness = 480 + index
            thickness_change = -10 - index % 5
            visual_change = index % 3 - 1
            if arm == 'treatment':
                thickness_change -= 80
                visual_change += treatment_visual_change
            baseline_letters = 55 + index % 7
            rows.append((arm, baseline_thickness,
                         baseline_thickness + thickness_change,
                         baseline_letters, baseline_letters + visual_change))
    return rows


def main():
    benefit = make_world(10)
    harm = make_world(-10)
    # Both screens receive arm, baseline and follow-up OCT, and baseline acuity.
    assert [row[:4] for row in benefit] == [row[:4] for row in harm]
    thickness_benefit = difference_in_change(benefit, 1, 2)
    thickness_harm = difference_in_change(harm, 1, 2)
    vision_benefit = difference_in_change(benefit, 3, 4)
    vision_harm = difference_in_change(harm, 3, 4)
    assert thickness_benefit == thickness_harm == -80
    assert vision_benefit == 10 and vision_harm == -10
    # This threshold is illustrative and is absent from the catalog criteria.
    for name, thickness, vision in (
        ('A', thickness_benefit, vision_benefit),
        ('B', thickness_harm, vision_harm),
    ):
        print(f'World {name}: OCT contrast {int(thickness):+d} um, '
              f'acuity contrast {int(vision):+d} ETDRS letters, '
              f'example OCT screen passes: {thickness <= -50}')
    print('All 80 records match on the inputs available to the OCT screen.')
    print(f'The acuity contrasts differ by {vision_benefit - vision_harm} letters.')


if __name__ == '__main__':
    main()
