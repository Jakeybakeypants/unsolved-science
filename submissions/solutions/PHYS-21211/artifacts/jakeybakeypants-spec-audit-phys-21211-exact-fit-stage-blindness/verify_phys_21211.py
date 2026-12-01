from fractions import Fraction as F

# SI numerical values for the wide-channel, steady uniform-flow model.
# Compare Manning and stage-independent Darcy closures on the same reaches.
g = F(981, 100)
sqrt_s = F(1, 50)
s = sqrt_s ** 2
h0 = F(1)
t = F(5, 4)
h1 = t ** 6


def darcy_factor(h, u):
    return 8 * g * h * s / u ** 2


max_cal_error = F(0)
for root_k, observed_u in [(F(1, 5), F(1)), (F(3, 10), F(2, 3)), (F(2, 5), F(1, 2))]:
    k = root_k ** 2
    n = root_k / 10
    f0 = darcy_factor(h0, observed_u)
    u_m0 = sqrt_s / n
    u_d0 = observed_u
    assert f0 * u_d0 ** 2 == 8 * g * h0 * s
    max_cal_error = max(max_cal_error, abs(u_m0 - observed_u), abs(u_d0 - observed_u))
    u_m1 = t ** 4 * sqrt_s / n
    u_d1 = t ** 3 * u_d0
    assert f0 * u_d1 ** 2 == 8 * g * h1 * s
    f_m1 = darcy_factor(h1, u_m1)
    f_d1 = darcy_factor(h1, u_d1)
    assert u_m1 / u_d1 == F(5, 4)
    assert f_m1 / f_d1 == F(16, 25)
    print(f'k={k} m: U_Manning={u_m1}, U_Darcy={u_d1} m/s; f_Manning={f_m1}, f_Darcy={f_d1}')

assert max_cal_error == 0
print(f'Maximum exact calibration velocity error across both closures: {max_cal_error} m/s')
print(f'Unseen depth: {h1} m; Manning predicts 25% higher velocity and 36% lower Darcy friction factor than constant Darcy at every reach.')
