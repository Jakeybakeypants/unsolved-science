from fractions import Fraction as Q


def main():
    # Outgoing Schwarzschild coordinates, mass M = -1, in G = c = 1 units.
    # ds^2 = -f du^2 - 2 du dr + r^2 dOmega^2, f = 1 + 2/r.
    # g_rr = 0 and g_ur = -1 are constant, so Gamma^a_rr = 0.
    # Thus u and angles constant, r = affine parameter, is an outgoing null ray.
    # With x = 1/r, the rescaled metric x^2 ds^2 has (u,x) block
    # [[-x^2(1+2x), 1], [1, 0]]. Its determinant is -1 and its
    # inverse xx entry vanishes at x=0: the ray ends on future null infinity.
    x = Q(0)
    uu, ux, xx = -x*x*(1+2*x), Q(1), Q(0)
    det = uu*xx - ux*ux
    assert det == -1 and uu/det == 0
    print(f'At null infinity: rescaled radial determinant={det}, normal norm={uu/det}')

    # For every r>0, the Ricci-flatness identities reduce to zero:
    # (r f)\' - 1 = 0 and (r^2 f\')\' = 0, since r f = r+2 and r^2 f\' = -2.
    # The curvature identity below reduces algebraically to K = 48/r^6.
    # In static coordinates a t=constant slice has radial length element
    # dr/sqrt(f), strictly less than dr; r=0 is a finite-distance missing end.
    previous = None
    for n in (1, 2, 4, 8, 16):
        r = Q(1, n)
        f = 1 + 2/r
        fp = -2/r**2
        fpp = 4/r**3
        assert f + r*fp - 1 == 0 and 2*r*fp + r*r*fpp == 0
        k = fpp**2 + 4*(fp/r)**2 + 4*((1-f)/r**2)**2
        assert k == 48*n**6
        assert 0 < 1/f < 1
        if previous is not None:
            assert k/previous == 64
        previous = k
        print(f'r={r}: f={f}, Kretschmann={k}, radial metric on static slice={1/f}')
    print('Exact identities: K=48/r^6; halving r multiplies K by 64.')
    print('Past affine length from r=1 to the singular end is 1; static-slice radial distance to that end is less than 1.')
    print('A visible vacuum singularity is certified, but these static data are incomplete and already singular at their missing end.')


if __name__ == '__main__':
    main()
