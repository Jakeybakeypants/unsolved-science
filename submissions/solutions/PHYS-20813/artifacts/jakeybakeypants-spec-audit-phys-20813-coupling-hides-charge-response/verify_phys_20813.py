from math import isclose, sqrt


def evaluate(d33, s_e, epsilon_t, stress, area):
    # One-dimensional longitudinal constitutive law in SI units.
    # S = s_e * T + d33 * E and D = d33 * T + epsilon_t * E.
    determinant = s_e * epsilon_t - d33**2
    assert s_e > 0 and epsilon_t > 0 and determinant > 0
    k33 = abs(d33) / sqrt(s_e * epsilon_t)
    short_circuit_charge = d33 * stress * area
    return k33, short_circuit_charge, determinant


def main():
    compliance = 20e-12
    stress = 1e6
    area = 1e-6
    reference = evaluate(200e-12, compliance, 1e-8, stress, area)
    candidate = evaluate(400e-12, compliance, 4e-8, stress, area)
    k_ref, q_ref, det_ref = reference
    k_candidate, q_candidate, det_candidate = candidate
    coupling_error = abs(k_candidate - k_ref) / k_ref
    charge_error = abs(q_candidate - q_ref) / abs(q_ref)
    assert isclose(coupling_error, 0.0, abs_tol=1e-14)
    assert isclose(charge_error, 1.0, rel_tol=1e-14)
    print(f'Positive stability determinants: {det_ref:.3e}, {det_candidate:.3e}')
    print(f'Longitudinal coupling: {k_ref:.9f} vs {k_candidate:.9f}, relative error {coupling_error:.1%}')
    print(f'Short-circuit charge at 1 MPa over 1 mm^2: {q_ref * 1e12:.0f} vs {q_candidate * 1e12:.0f} pC')
    print(f'Relative charge error despite exact coupling agreement: {charge_error:.0%}')


if __name__ == '__main__':
    main()
