from fractions import Fraction as Q


NODES = (Q(0), Q(1, 4), Q(1, 2), Q(3, 4))


def perturbation_jet(t):
    # Track the value and first two derivatives of the product.
    p, dp, ddp = Q(1), Q(0), Q(0)
    for a in NODES:
        x = t - a
        f, df, ddf = x**3, 3*x**2, 6*x
        p, dp, ddp = p*f, dp*f + p*df, ddp*f + 2*dp*df + p*ddf
    return p, dp, ddp


def profile_jet(t):
    d = 1 - t
    return 1/d, 1/d**2, 2/d**3


def residual(t, sign, perturbed=False):
    u, _, utt = profile_jet(t)
    if perturbed:
        p, _, ddp = perturbation_jet(t)
        u, utt = u + p, utt + ddp
    # The profiles are spatially constant on the interior cone.
    return utt - 2*sign*u**3


def main():
    assert perturbation_jet(Q(0)) == (0, 0, 0)
    for t in NODES:
        assert perturbation_jet(t) == (0, 0, 0)
        assert residual(t, 1) == residual(t, 1, True) == 0
    probe = Q(1, 8)
    good = residual(probe, 1)
    forged = residual(probe, 1, True)
    wrong_sign = residual(probe, -1)
    assert good == 0 and forged != 0 and wrong_sign == Q(2048, 343)
    d = 5
    dilation = 16
    energy_ratio = Q(dilation)**(4-d)
    assert energy_ratio == Q(1, 16)
    print('Exact focusing checks: 4/4 zero for both profiles; initial value and velocity agree.')
    print(f'Unchecked t={probe}: true residual={good}, perturbed residual={forged}')
    print(f'Same true profile with the opposite PDE sign: residual={wrong_sign}')
    print(f'd={d}: dilation {dilation} multiplies every cubic-wave energy term by {energy_ratio}.')


if __name__ == '__main__':
    main()
