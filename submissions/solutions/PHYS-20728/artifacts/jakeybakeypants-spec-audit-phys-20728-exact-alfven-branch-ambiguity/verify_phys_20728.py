def residual_coefficients(flow, alfven_speed, k, omega, sign):
    # Both residuals are multiples of the phase derivative of b.
    # For b = (cos(phase), sin(phase)) and u = sign * b:
    # (dt + flow * dz)u = alfven_speed * dz b
    # (dt + flow * dz)b = alfven_speed * dz u
    advected_phase = flow * k - omega
    return (sign * advected_phase - alfven_speed * k,
            advected_phase - alfven_speed * k * sign)


def probe_signature(k, omega, z):
    # Exact coefficients of the phase in the fixed unit-amplitude basis.
    # Equal signatures imply equal magnetic vectors for every real t.
    return (k * z, -omega)


flow, alfven_speed = 3, 1
observed_signature = (0, -4)
candidates = [(1, 4, -1), (2, 4, 1)]
for k, omega, sign in candidates:
    residuals = residual_coefficients(flow, alfven_speed, k, omega, sign)
    signature = probe_signature(k, omega, 0)
    assert residuals == (0, 0)
    assert signature == observed_signature
    # The unit transverse magnetic vector at z = t = 0 is (1, 0).
    velocity = (sign, 0)
    print(f'k={k}, omega={omega}, u/b sign={sign:+d}, residual coefficients={residuals}, magnetic phase coefficients={signature}, transverse velocity at origin={velocity}')

assert candidates[1][0] == 2 * candidates[0][0]
assert candidates[1][2] == -candidates[0][2]
print('The exact residual-plus-magnetic-trace check accepts both branches.')
print('Magnetic trace discrepancy: identically zero for all time.')
print('Wavenumber ratio: 2; wavelength ratio: 1/2; propagation signs relative to the plasma: opposite.')
print('One transverse velocity measurement at the origin distinguishes them: -1 versus +1.')