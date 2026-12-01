from math import exp, sqrt


def trajectory(rate, mineralized_fraction, times):
    states = []
    for t in times:
        dissolved = exp(-rate * t)
        removed = 1.0 - dissolved
        sorbed = (1.0 - mineralized_fraction) * removed
        mineralized = mineralized_fraction * removed
        assert abs(dissolved + sorbed + mineralized - 1.0) < 1e-12
        states.append((dissolved, sorbed, mineralized))
    return states


def rmse(prediction, reference, columns):
    errors = [(p[i] - r[i]) ** 2 for p, r in zip(prediction, reference) for i in columns]
    return sqrt(sum(errors) / len(errors))


def main():
    times = [i / 10.0 for i in range(31)]
    reference = trajectory(1.0, 1.0, times)
    baseline = trajectory(0.8, 1.0, times)
    sorption_only = trajectory(1.0, 0.0, times)
    baseline_water = rmse(baseline, reference, (0,))
    sorption_water = rmse(sorption_only, reference, (0,))
    baseline_joint = rmse(baseline, reference, (0, 2))
    sorption_joint = rmse(sorption_only, reference, (0, 2))
    fate_gap = abs(reference[-1][2] - sorption_only[-1][2])
    assert sorption_water == 0.0 < baseline_water
    assert baseline_joint < sorption_joint
    assert fate_gap > 0.95
    print('Synthetic benchmark: dissolved pollutant versus pollutant fate')
    print(f'Dissolved-only RMSE: baseline={baseline_water:.8f}, sorption-only={sorption_water:.8f}')
    print(f'Dissolved-plus-mineralized RMSE: baseline={baseline_joint:.8f}, sorption-only={sorption_joint:.8f}')
    print(f'Final mineralized fraction: reference={reference[-1][2]:.8f}, sorption-only={sorption_only[-1][2]:.8f}, gap={fate_gap:.8f}')
    print('The models have identical dissolved trajectories at every time, not just on this grid.')


if __name__ == '__main__':
    main()
