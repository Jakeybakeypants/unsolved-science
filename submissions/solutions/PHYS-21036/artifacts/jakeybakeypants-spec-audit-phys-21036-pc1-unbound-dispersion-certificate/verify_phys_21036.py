from fractions import Fraction as Q

# Parallel left-hand mode in a cold, neutral electron-proton plasma.
# Angular frequencies are scaled by the angular frequency of a 1 Hz wave.
# Use a fixed rational ion-to-electron mass ratio in this model.
M = 1836
W = Q(1)
N = Q(1000)


def certificate(gyro):
    # gyro is the proton gyrofrequency; p is the squared proton plasma frequency.
    d = (gyro - W) * (W + M * gyro)
    p = (N * N - 1) * d / (M + 1)
    assert gyro > W and p > 0

    # Verify the candidate using the separate ion and electron terms.
    ion_term = p / (W * (W - gyro))
    electron_term = M * p / (W * (W + M * gyro))
    assert 1 - ion_term - electron_term == N * N

    # Differentiate the species terms at fixed density and background field.
    dn2_dw = (p * (2 * W - gyro) / (W * (W - gyro)) ** 2
              + M * p * (2 * W + M * gyro) / (W * (W + M * gyro)) ** 2)
    # k = omega * n / c, so v_group / c is the reciprocal of n + omega * dn/domega.
    vg_over_c = 1 / (N + W * dn2_dw / (2 * N))
    assert 0 < vg_over_c < 1
    return p, vg_over_c


def main():
    gyro_a, gyro_b = Q(5, 4), Q(4)
    p_a, vg_a = certificate(gyro_a)
    p_b, vg_b = certificate(gyro_b)
    ratio = vg_b / vg_a
    assert ratio > Q(5, 2)
    print('Both exact certificates: f = 1 Hz, ck/omega = 1000, n^2 = 1000000, left-hand mode')
    print(f'Case A: gyro/omega = {gyro_a}, omega_pi^2/omega^2 = {p_a}, v_group/c = {float(vg_a):.9g}')
    print(f'Case B: gyro/omega = {gyro_b}, omega_pi^2/omega^2 = {p_b}, v_group/c = {float(vg_b):.9g}')
    print(f'Exact density ratio B/A = {p_b / p_a}')
    print(f'Exact group-speed ratio B/A = {ratio} = {float(ratio):.6f}, strictly greater than 2.5')
    print('The dispersion residual is exactly zero in both cases. Only display values are rounded.')


if __name__ == '__main__':
    main()
