from fractions import Fraction


def optical_depths(dust_mass, opacity_scale, opacity_shape, projected_area):
    return tuple(dust_mass * opacity_scale * shape / projected_area
                 for shape in opacity_shape)


def main():
    projected_area = Fraction(100)
    opacity_shape = (Fraction(1), Fraction(3, 2), Fraction(5, 2), Fraction(4))
    models = ((Fraction(2), Fraction(5)), (Fraction(20), Fraction(1, 2)))
    baseline, alternative = (
        optical_depths(mass, scale, opacity_shape, projected_area)
        for mass, scale in models
    )
    residuals = tuple(b - a for a, b in zip(baseline, alternative))
    mass_ratio = models[1][0] / models[0][0]
    assert all(depth > 0 for depth in baseline)
    assert residuals == (0,) * len(opacity_shape)
    assert mass_ratio == 10
    print('Model A (dust mass, opacity scale):', tuple(map(str, models[0])))
    print('Model B (dust mass, opacity scale):', tuple(map(str, models[1])))
    print('Optical depths in four bands:', ', '.join(map(str, baseline)))
    print('Exact optical-depth residuals:', ', '.join(map(str, residuals)))
    print('Dust mass ratio B/A:', mass_ratio)
    print('Equal optical depths give identical transmission and isothermal emission at fixed temperature and area.')


if __name__ == '__main__':
    main()
