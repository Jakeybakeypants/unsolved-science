from fractions import Fraction as Q


def resistance(cohesion, friction, normal, pore):
    return cohesion + friction * (normal - pore)


def margin(model, normal, pore, driving):
    return resistance(*model, normal, pore) - driving


def sign(value):
    return (value > 0) - (value < 0)


def main():
    # Synthetic stress-equivalent example in kPa; not a Vaiont reconstruction.
    a = (Q(20), Q(1, 2))
    b = (Q(5), Q(3, 4))
    normal, onset_pore, driving = Q(100), Q(40), Q(50)
    effective = normal - onset_pore
    assert a != b
    for cohesion, friction in (a, b):
        assert cohesion >= 0 and friction > 0
        assert cohesion == driving - friction * effective
        assert margin((cohesion, friction), normal, onset_pore, driving) == 0
    print(f'Both models fit onset exactly: effective normal stress = {effective}, driving stress = {driving} kPa')
    print('One independent constraint for two parameters: cohesion + 60 * friction = 50')
    # The identity below holds for all pore stresses on the fixed-load path.
    for model in (a, b):
        cohesion, friction = model
        assert cohesion + friction * normal - driving == friction * onset_pore
    for pore in range(100):
        assert sign(margin(a, normal, pore, driving)) == sign(margin(b, normal, pore, driving))
    print('Identical stable/onset/unstable labels on the fixed-load path: margin = friction * (40 - pore)')
    # Idealized drawdown lowers pore pressure but also removes buttressing.
    test_pore, test_driving = Q(30), Q(56)
    ma = margin(a, normal, test_pore, test_driving)
    mb = margin(b, normal, test_pore, test_driving)
    assert (ma, mb) == (Q(-1), Q(3, 2))
    assert ma < 0 < mb
    print(f'Same drawdown input: pore = {test_pore}, net driving = {test_driving} kPa')
    print(f'Model A margin = {ma} kPa (unstable); model B margin = +{mb} kPa (stable)')


if __name__ == '__main__':
    main()
