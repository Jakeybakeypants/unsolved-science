from math import isfinite

E = 1.602176634e-19
M_E = 9.1093837139e-31
N = 1.0e28
MU = 1.0e-3
TOL = 0.01
FIELDS = (-20.0, -2.0, 0.0, 2.0, 20.0)


def mobility(model):
    mass, tau = model
    return E * tau / mass


def dc_tensor(model, field):
    mu = mobility(model)
    u = mu * field
    s = N * E * mu / (1.0 + u * u)
    return (s, -s * u, s * u, s)


def optical_real(model, omega):
    _, tau = model
    return N * E * mobility(model) / (1.0 + (omega * tau) ** 2)


def screen(model):
    # Positive finite mass and relaxation time give a causal, passive Drude response.
    return all(isfinite(x) and x > 0.0 for x in model)


reference = (M_E, MU * M_E / E)
candidate = (10.0 * M_E, 10.0 * reference[1])
omega = 1.0 / reference[1]
assert screen(reference) and screen(candidate)
errors = []
for field in FIELDS:
    for target, predicted in zip(dc_tensor(reference, field), dc_tensor(candidate, field)):
        errors.append(abs(predicted - target) / abs(target) if target else abs(predicted) / (N * E * MU))
dc_error = max(errors)
ref_optical = optical_real(reference, omega)
cand_optical = optical_real(candidate, omega)
optical_error = abs(cand_optical - ref_optical) / ref_optical
pass_dc = screen(candidate) and dc_error <= TOL
pass_dc_optical = pass_dc and optical_error <= TOL
assert dc_error < 1.0e-14
assert abs(ref_optical / cand_optical - 50.5) < 1.0e-12
assert pass_dc and not pass_dc_optical
print('Synthetic Drude reference, not a live verifier or a lab result')
print(f'Maximum componentwise DC tensor error across {len(FIELDS)} fields: {dc_error:.3e}')
print(f'Optical test at angular frequency {omega:.6g} rad/s')
print(f'Re(sigma) reference: {ref_optical:.6g} S/m; candidate: {cand_optical:.6g} S/m')
print(f'Optical mismatch: {ref_optical / cand_optical:.1f}x; relative error {optical_error:.2%}')
print(f'At {TOL:.0%} tolerance: DC-only confirmation = {pass_dc}; DC plus optical confirmation = {pass_dc_optical}')
