from fractions import Fraction as Q


def reduced_rate(vud_sq, lam):
    return vud_sq * (1 + 3 * lam**2)


def beta_asymmetry(lam):
    return -2 * lam * (lam + 1) / (1 + 3 * lam**2)


# Leading-order allowed neutron decay, with common rate factors divided out.
# These are two candidate parameter points, not fits to experimental data.
lam_a = Q(-51, 40)
lam_b = Q(-32, 25)
u_a = Q(9737, 10000)**2
rate_a = reduced_rate(u_a, lam_a)
u_b = rate_a / (1 + 3 * lam_b**2)
rate_b = reduced_rate(u_b, lam_b)
a_a = beta_asymmetry(lam_a)
a_b = beta_asymmetry(lam_b)
du = abs(u_a - u_b)
da = abs(a_a - a_b)

assert 0 < u_b < u_a < 1
assert rate_a == rate_b
assert du > Q(1, 200)
assert da > Q(1, 1000)

print('Exact reduced-rate residual:', rate_b - rate_a)
print('Common exact reduced rate:', rate_a)
print(f'Point A: lambda={lam_a}, |V_ud| squared={float(u_a):.9f}, A0={float(a_a):.9f}')
print(f'Point B: lambda={lam_b}, |V_ud| squared={float(u_b):.9f}, A0={float(a_b):.9f}')
print(f'Exact |V_ud| squared gap: {du} (about {float(du):.9f})')
print(f'Exact beta-asymmetry gap: {da} (about {float(da):.9f})')
print('Both points match the rate exactly but predict different beta asymmetries.')
