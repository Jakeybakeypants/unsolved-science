from fractions import Fraction as F


def step(model, n, pump, half_times):
    # Pump is the excitation rate per unoccupied center, in inverse microseconds.
    # The dwell time is half_times times ln(2) / (pump + kr + knr).
    # Evaluating the exponential at that dwell time gives an exact rational.
    count, kr, knr = model
    steady = F(count * pump, pump + kr + knr)
    return steady + (n - steady) * F(1, 2 ** half_times)


def main():
    bright = (100, 9, 1)
    dark = (900, 1, 9)
    assert sum(bright[1:]) == sum(dark[1:]) == 10
    assert bright[0] * bright[1] == dark[0] * dark[1] == 900
    yield_bright = F(bright[1], sum(bright[1:]))
    yield_dark = F(dark[1], sum(dark[1:]))
    assert yield_bright - yield_dark == F(4, 5)
    print(f'Identical decay lifetime: {F(1, 10)} microseconds')
    print(f'Identical saturated photon rate: 900 per microsecond')
    print(f'Internal radiative yields: {yield_bright} versus {yield_dark}')
    print('Pump rate | Dwell half-times | Photon rate, both models | Nonradiative rate ratio')
    nb = nd = F(0)
    for pump, half_times in [(1, 1), (10, 2), (0, 3), (100, 1), (2, 4), (0, 2)]:
        nb = step(bright, nb, pump, half_times)
        nd = step(dark, nd, pump, half_times)
        photons_b, photons_d = bright[1] * nb, dark[1] * nd
        assert photons_b == photons_d > 0
        loss_ratio = dark[2] * nd / (bright[2] * nb)
        assert loss_ratio == 81
        print(f'{pump} | {half_times} | {photons_b} | {loss_ratio}')
    # For any common pump waveform u(t), the observed photon rate J obeys
    # dJ/dt = u(t) * (N * kr) - (u(t) + kr + knr) * J.
    # Thus equality is not limited to the exact sample times tested above.
    print('PASS: zero photon-rate residual for every common pump waveform from empty centers, despite an 80-percentage-point yield difference.')


if __name__ == '__main__':
    main()
