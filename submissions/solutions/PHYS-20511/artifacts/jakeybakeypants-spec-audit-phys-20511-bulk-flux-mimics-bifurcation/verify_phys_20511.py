from math import exp, expm1, isclose

# Chemostatted reversible reaction channels. Energies are in kBT.
# D donates two electrons; H and L each accept one electron.
# The stoichiometric entries count D oxidized, H reduced, L reduced,
# and auxiliary fuel consumed. The fuel reaction is redox-neutral.
H, L, FUEL = -4.0, 2.0, -6.0
AB = [(1, (1, 1, 1, 0), H + L, 1.0)]
PARALLEL = [
    (2, (1, 2, 0, 0), 2 * H, 0.5),
    (0, (1, 0, 2, 1), 2 * L + FUEL, 0.5),
]


def fluxes(channels, high_oxidized_activity=1.0):
    out = [0.0] * 4
    for high_order, counts, dg, reference_net in channels:
        d, h, l, fuel = counts
        assert h + l == 2 * d and high_order == h
        assert dg == h * H + l * L + fuel * FUEL
        k_forward = reference_net / -expm1(dg)
        k_reverse = k_forward * exp(dg)
        assert k_forward > 0 and k_reverse > 0
        assert isclose(k_reverse / k_forward, exp(dg), rel_tol=1e-12)
        # All other reactant and product activities remain at one.
        net = k_forward * high_oxidized_activity ** high_order - k_reverse
        for i, count in enumerate(counts):
            out[i] += count * net
    return out


def close(a, b):
    return isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)


a, b = fluxes(AB), fluxes(PARALLEL)
assert all(close(x, y) and close(x, 1) for x, y in zip(a[:3], b[:3]))
assert close(a[3], 0) and close(b[3], 0.5)
assert L > 0 and 2 * L + FUEL < 0
print(f'Low-branch free energy without fuel: {L:+.1f} kBT per electron')
print(f'Coupled baseline fluxes (D, H, L): {tuple(round(x, 12) for x in a[:3])}')
print(f'Parallel baseline fluxes (D, H, L): {tuple(round(x, 12) for x in b[:3])}')
print(f'Auxiliary fuel flux, coupled vs parallel: {a[3]:.6f} vs {b[3]:.6f}')

# At this H oxidant activity the mixed H/L reaction is at equilibrium.
activity = exp(H + L)
a_test, b_test = fluxes(AB, activity), fluxes(PARALLEL, activity)
assert close(a_test[2], 0) and close(b_test[2], 1)
print(f'H oxidant activity after intervention: {activity:.9f}')
print(f'Low-branch flux after intervention, coupled vs parallel: {a_test[2]:.6f} vs {b_test[2]:.6f}')
print('PASS: identical baseline redox fluxes do not identify branch coupling.')
