from fractions import Fraction as F


def lens(x, point_mass, sheet):
    ratio = point_mass / (x * x)
    beta = (1 - sheet) * x - point_mass / x
    magnification = 1 / ((1 - sheet + ratio) * (1 - sheet - ratio))
    return beta, magnification


def main():
    # Masses are in the same dimensionless lensing units.
    models = ((F(2), F(0)), (F(1), F(1, 2)))
    disk_radius = F(5)
    for images, expected_ratio in (((F(2), F(-1)), F(4)),
                                   ((F(4), F(-1, 2)), F(64))):
        fits = []
        for mass, sheet in models:
            assert all(0 < abs(x) < disk_radius for x in images)
            beta_a, mu_a = lens(images[0], mass, sheet)
            beta_b, mu_b = lens(images[1], mass, sheet)
            assert beta_a - beta_b == 0
            # Outside the disk the odd lens map is x - total_mass / x,
            # strictly increasing on each exterior branch.
            total_mass = mass + sheet * disk_radius**2
            assert abs(beta_a) < disk_radius - total_mass / disk_radius
            fits.append((beta_a, mu_a, mu_b))
        beta0, mu0a, mu0b = fits[0]
        beta1, mu1a, mu1b = fits[1]
        ratio0, ratio1 = abs(mu0a / mu0b), abs(mu1a / mu1b)
        assert beta1 == beta0 / 2
        assert ratio0 == ratio1 == expected_ratio
        assert mu1a == 4 * mu0a and mu1b == 4 * mu0b
        print(f'Images {images[0]}, {images[1]}: exact source residuals 0, 0; flux ratios {ratio0}, {ratio1}; absolute magnification factor {abs(mu1a / mu0a)}')
    enclosed = [mass + sheet * F(2)**2 for mass, sheet in models]
    assert enclosed == [F(2), F(3)]
    percent = 100 * (enclosed[1] / enclosed[0] - 1)
    print(f'Enclosed projected masses at radius 2: {enclosed[0]} versus {enclosed[1]} ({percent}% difference)')
    print('Exact agreement on image positions and flux ratios does not identify enclosed mass.')


if __name__ == '__main__':
    main()
