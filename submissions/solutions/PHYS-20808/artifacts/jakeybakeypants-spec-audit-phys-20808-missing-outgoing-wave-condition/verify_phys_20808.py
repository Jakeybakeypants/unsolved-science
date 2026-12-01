from fractions import Fraction as F


def mon(r=0, x=0, c=1):
    return {(r, x): F(c)} if c else {}


def add(*terms):
    out = {}
    for p in terms:
        for k, v in p.items():
            out[k] = out.get(k, 0) + v
    return {k: v for k, v in out.items() if v}


def mul(a, b):
    return add(*(mon(i + k, j + l, v * w)
                 for (i, j), v in a.items() for (k, l), w in b.items()))


def neg(p):
    return mul(mon(c=-1), p)


def deriv(p, axis):
    return add(*(mon(i - (axis == 0), j - (axis == 1), v * (i, j)[axis])
                 for (i, j), v in p.items() if (i, j)[axis]))


def at(p, r, x):
    return sum(v * F(r) ** i * F(x) ** j for (i, j), v in p.items())


# Stationary axisymmetric split monopole, in rationalized units with c=1.
# x=cos(theta). Store E_theta=sin(theta)*e and B_phi=sin(theta)*b.
# Check smooth bulk equations on both sides of the equatorial sheet.
R, inv_r, inv_r2 = mon(r=1), mon(r=-1), mon(r=-2)
sin2 = add(mon(), mon(x=2, c=-1))
omega = F(1, 2)
fluxes = {}
for branch in (1, -1):
    hemisphere_flux_polys = []
    for q in (1, -1):
        br = mon(r=-2, c=q)
        e = mon(r=-1, c=-omega * q)
        b = mul(mon(c=branch), e)
        assert not mul(inv_r2, deriv(mul(mon(r=2), br), 0))
        assert not mul(inv_r, deriv(mul(R, e), 0))
        rho = neg(mul(inv_r, deriv(mul(sin2, e), 1)))
        jr = neg(mul(inv_r, deriv(mul(sin2, b), 1)))
        assert not mul(inv_r, deriv(mul(R, b), 0))
        assert not mul(inv_r, deriv(br, 1))
        # E dot B=0 by component support; the only possible force is theta.
        assert not add(mul(rho, e), neg(mul(jr, b)))
        dominance = add(mul(br, br), mul(sin2, add(mul(b, b), neg(mul(e, e)))))
        assert dominance == mon(r=-4)
        # The rotating conductor condition at r=1; this identity holds at any r.
        assert not add(e, mul(mon(r=1, c=omega), br))
        assert at(dominance, 2, 0) == F(1, 16)
        hemisphere_flux_polys.append(mul(mon(r=2), mul(sin2, mul(e, b))))
    # Both hemispheres have the same r^2 S_r polynomial. The fields flip
    # at x=0; the normal B and tangential E are zero on both sides of the sheet.
    p, south = hemisphere_flux_polys
    assert p == south and all(i == 0 for i, j in p)
    # Integrate over x in [-1,1]; azimuthal integration multiplies by 2*pi.
    flux_over_pi = 2 * sum(v * F(1 - (-1) ** (j + 1), j + 1)
                           for (i, j), v in p.items())
    fluxes[branch] = flux_over_pi
    print(f'branch {branch:+d}: exact bulk and surface checks pass; luminosity/pi = {flux_over_pi}')
assert fluxes == {1: F(2, 3), -1: F(-2, 3)}
print(f'Same prescribed B_r and corotation condition; luminosity difference/pi = {fluxes[1] - fluxes[-1]}')
print('Only the positive branch is outgoing. This tests the specification, not the pending adapter.')
