from math import isclose, pi

RHO = 1.225
RADIUS = 40.0
AREA = pi * RADIUS**2
Q0 = 0.15
TIP_SPEED_CUTOFF = 12.0
WINDS = (6.0, 8.0, 10.0, 12.0)
CP_MAX = Q0 * TIP_SPEED_CUTOFF / 4


def torque_coefficient(tip_speed_ratio):
    return Q0 * max(0.0, 1.0 - tip_speed_ratio / TIP_SPEED_CUTOFF)


def score(target_ratio):
    # One fixed quadratic generator load, Q_load = k * omega**2.
    k = 0.5 * RHO * AREA * RADIUS**3
    k *= torque_coefficient(target_ratio) / target_ratio**2
    torques, powers = [], []
    for wind in WINDS:
        omega = target_ratio * wind / RADIUS
        wind_power = 0.5 * RHO * AREA * wind**3
        torque_scale = 0.5 * RHO * AREA * RADIUS * wind**2
        torque = torque_scale * torque_coefficient(omega * RADIUS / wind)
        power = torque * omega
        assert isclose(torque, k * omega**2, rel_tol=1e-12)
        net_slope = -torque_scale * Q0 * RADIUS / (TIP_SPEED_CUTOFF * wind) - 2 * k * omega
        assert net_slope < 0.0
        assert 0.0 < power / wind_power <= CP_MAX + 1e-12
        torques.append(torque)
        powers.append(power)
    return sum(torques) / len(WINDS), sum(powers) / len(WINDS)


assert CP_MAX < 16 / 27
base_q, base_p = score(6.0)
cand_q, cand_p = score(1.0)
assert isclose(cand_q / base_q, 11 / 6, rel_tol=1e-12)
assert isclose(cand_p / base_p, 11 / 36, rel_tol=1e-12)
print('Illustrative baseline and candidate; no deployed verifier invoked.')
print(f'Baseline:  {base_q:,.1f} N m mean torque, {base_p:,.1f} W mean shaft power')
print(f'Candidate: {cand_q:,.1f} N m mean torque, {cand_p:,.1f} W mean shaft power')
print(f'Torque change: {cand_q / base_q - 1:+.2%}')
print(f'Shaft power change: {cand_p / base_p - 1:+.2%}')
print('Mean torque ranks the candidate first; mean shaft power ranks the baseline first.')
