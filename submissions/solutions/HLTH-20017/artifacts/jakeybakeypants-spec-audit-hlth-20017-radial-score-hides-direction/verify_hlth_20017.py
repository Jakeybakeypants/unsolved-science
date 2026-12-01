from random import Random


def main():
    rng = Random(20017)
    count = 8192
    radial_loss = [0.0, 0.0]
    directional_sum = [0.0, 0.0, 0.0]

    for _ in range(count):
        u = rng.gauss(0.0, 1.0)
        v = rng.gauss(0.0, 1.0)
        reference = (2.0 * u, v)
        rotated = (v, 2.0 * u)
        baseline = (u, v)
        ref_x2, ref_y2 = (value * value for value in reference)
        ref_radius2 = ref_x2 + ref_y2
        directional_sum[0] += ref_x2 - ref_y2

        for index, (x, y) in enumerate((rotated, baseline)):
            x2, y2 = x * x, y * y
            radial_loss[index] += (x2 + y2 - ref_radius2) ** 2
            directional_sum[index + 1] += x2 - y2

    rotated_loss, baseline_loss = (loss / count for loss in radial_loss)
    ref_axis, rotated_axis, baseline_axis = (s / count for s in directional_sum)
    rotated_axis_error = abs(rotated_axis - ref_axis)
    baseline_axis_error = abs(baseline_axis - ref_axis)

    print(f'Radial squared-displacement MSE: rotated={rotated_loss:.6f}, baseline={baseline_loss:.6f}')
    print(f'Mean X^2 - Y^2: reference={ref_axis:.6f}, rotated={rotated_axis:.6f}, baseline={baseline_axis:.6f}')
    print(f'Directional error: rotated={rotated_axis_error:.6f}, baseline={baseline_axis_error:.6f}')
    print('Population directional moments: reference=3, rotated=-3, baseline=0')
    assert rotated_loss == 0.0 < baseline_loss
    assert ref_axis > 2.5 and rotated_axis < -2.5
    assert rotated_axis_error > baseline_axis_error
    print('Radial-score winner reverses the preferred axis and loses to the baseline on directional accuracy.')


if __name__ == '__main__':
    main()
