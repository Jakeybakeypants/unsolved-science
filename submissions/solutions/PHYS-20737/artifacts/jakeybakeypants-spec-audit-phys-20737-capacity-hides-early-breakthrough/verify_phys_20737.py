from fractions import Fraction as F


def captured_mass(points, flow, inlet):
    return flow * inlet * sum(
        (t1 - t0) * (1 - (r0 + r1) / 2)
        for (t0, r0), (t1, r1) in zip(points, points[1:])
    )


def breakthrough_time(points, threshold):
    for (t0, r0), (t1, r1) in zip(points, points[1:]):
        if r0 < threshold <= r1:
            return t0 + (t1 - t0) * (threshold - r0) / (r1 - r0)
    raise ValueError('Threshold was never reached')


def main():
    delayed = [(F(0), F(0)), (F(8), F(0)), (F(16), F(1)), (F(24), F(1))]
    early = [(F(0), F(0)), (F(24), F(1))]
    flow = F(1)  # L/h
    inlet = F(1)  # mg/L
    membrane_mass = F(1)  # g
    threshold = F(1, 10)
    minimum_service = F(6)  # illustrative hours

    results = []
    for label, points in [('Delayed', delayed), ('Early', early)]:
        assert all(t1 > t0 and 0 <= r0 <= r1 <= 1
                   for (t0, r0), (t1, r1) in zip(points, points[1:]))
        capacity = captured_mass(points, flow, inlet) / membrane_mass
        terminal_ratio = points[-1][1]
        breakthrough = breakthrough_time(points, threshold)
        service_pass = breakthrough >= minimum_service
        results.append((capacity, terminal_ratio, breakthrough, service_pass))
        print(f'{label}: captured mass per gram = {capacity} mg/g, '
              f'terminal outlet/inlet = {terminal_ratio}, '
              f'10% breakthrough = {float(breakthrough):.1f} h, '
              f'passes illustrative 6 h requirement = {service_pass}')

    assert results[0][:2] == results[1][:2] == (F(12), F(1))
    assert results[0][2:] == (F(44, 5), True)
    assert results[1][2:] == (F(12, 5), False)
    print(f'Exact breakthrough-time ratio = {results[0][2] / results[1][2]}')


if __name__ == '__main__':
    main()
