from math import isclose, pi


def mae(predictions, targets):
    return sum(abs(p - t) for p, t in zip(predictions, targets)) / len(targets)


def main():
    # Illustrative local crisis model, not a fit to water-boiling data.
    # Wall flux is a * f(z); both linear profiles have axial mean one.
    threshold = 1_000_000.0  # W/m^2
    heated_area = pi * 0.008 * 1.0  # m^2: tube diameter 8 mm, heated length 1 m
    profiles = {'uniform': (1.0, 1.0), 'ramped': (0.0, 2.0)}
    local_targets = []
    average_targets = []
    for name, (inlet, outlet) in profiles.items():
        mean = (inlet + outlet) / 2.0
        peak = max(inlet, outlet)
        amplitude = threshold / peak
        local = amplitude * peak
        average = amplitude * mean
        power = average * heated_area
        local_targets.append(local)
        average_targets.append(average)
        print(f'{name}: local CHF={local / 1e6:.3f} MW/m^2, heated-area average at crisis={average / 1e6:.3f} MW/m^2, crisis power={power / 1000:.3f} kW')
        if name == 'ramped':
            ratio = local * heated_area / power
            assert isclose(ratio, 2.0)
            print(f'Ramped case: treating local CHF as the average overstates crisis power by {ratio:.1f}x')

    # Hold cases, baseline, candidate outputs and loss fixed; change only the label definition.
    baseline = [800_000.0, 800_000.0]
    candidates = {'local-output': local_targets, 'average-output': average_targets}
    for label, targets, winner in [('local', local_targets, 'local-output'), ('average', average_targets, 'average-output')]:
        baseline_loss = mae(baseline, targets)
        losses = {name: mae(values, targets) for name, values in candidates.items()}
        print(f'{label} label: baseline MAE={baseline_loss / 1000:.0f} kW/m^2')
        for name, loss in losses.items():
            result = 'beats baseline' if loss < baseline_loss else 'does not beat baseline'
            print(f'  {name}: MAE={loss / 1000:.0f} kW/m^2; {result}')
        assert [name for name, loss in losses.items() if loss < baseline_loss] == [winner]
    print('The baseline-beating result reverses solely with the definition of the target.')


if __name__ == '__main__':
    main()
