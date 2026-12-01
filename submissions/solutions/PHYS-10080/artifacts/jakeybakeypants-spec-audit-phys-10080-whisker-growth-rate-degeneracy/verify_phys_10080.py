from fractions import Fraction as Q


def resistance(path, bulk, interface):
    return path * bulk + interface


def growth_rate(stress, path, bulk, interface):
    drive = max(0, stress - 1)
    return Q(drive, resistance(path, bulk, interface))


def length_history(protocol, path, bulk, interface):
    length = Q(0)
    history = [length]
    for stress, duration in protocol:
        length += duration * growth_rate(stress, path, bulk, interface)
        history.append(length)
    return history


def main():
    # Parameters are normalized bulk resistance per unit path and interface resistance.
    transport_limited = (9, 1)
    interface_limited = (1, 9)
    models = (transport_limited, interface_limited)
    baseline, intervention = 1, 4
    protocol = ((0, 2), (2, 3), (5, 2), (1, 4), (3, 1))
    histories = [length_history(protocol, baseline, *model) for model in models]
    error = max(abs(a - b) for a, b in zip(*histories))
    assert error == 0
    print(f'At path {baseline}, maximum length discrepancy: {error}')
    print('Shared length history:', ', '.join(map(str, histories[0])))

    bulk_fractions = [Q(baseline * m[0], resistance(baseline, *m)) for m in models]
    assert bulk_fractions == [Q(9, 10), Q(1, 10)]
    print('Bulk share of total resistance:', ', '.join(map(str, bulk_fractions)))

    rates = [growth_rate(5, intervention, *model) for model in models]
    assert rates == [Q(4, 37), Q(4, 13)]
    ratio = rates[1] / rates[0]
    assert ratio == Q(37, 13)
    print(f'At path {intervention}, same-stress rates: {rates[0]} vs {rates[1]}')
    print(f'Rate ratio after intervention: {ratio} ({float(ratio):.3f}x)')

    # Each known-path resistance observation contributes one row (path, 1).
    same_path_det = baseline - baseline
    varied_path_det = baseline - intervention
    assert same_path_det == 0 and varied_path_det != 0
    print(f'Resistance design determinants: fixed path {same_path_det}, varied path {varied_path_det}')


if __name__ == '__main__':
    main()
