from fractions import Fraction


def linear_step(amplitude: Fraction, growth: Fraction) -> Fraction:
    return growth * amplitude


def nonlinear_step(amplitude: Fraction, growth: Fraction) -> Fraction:
    return growth * amplitude / (1 + (growth - 1) * amplitude)


def main() -> None:
    # Exact unit-step maps for linear growth and logistic saturation.
    initial = Fraction(1, 3)
    observed = Fraction(1, 2)
    linear_growth = observed / initial
    nonlinear_growth = observed * (1 - initial) / (initial * (1 - observed))

    linear_fit = linear_step(initial, linear_growth)
    nonlinear_fit = nonlinear_step(initial, nonlinear_growth)
    assert linear_fit == nonlinear_fit == observed
    print(f'Y=0: both amplitudes = {initial}')
    print(f'Fitted growth factors: linear={linear_growth}, nonlinear={nonlinear_growth}')
    print(f'Y=1: linear={linear_fit}, nonlinear={nonlinear_fit}; both residuals are exactly zero')

    linear_prediction = linear_step(linear_fit, linear_growth)
    nonlinear_prediction = nonlinear_step(nonlinear_fit, nonlinear_growth)
    gap = linear_prediction - nonlinear_prediction
    assert (linear_prediction, nonlinear_prediction, gap) == (
        Fraction(3, 4), Fraction(2, 3), Fraction(1, 12)
    )
    print(f'Y=2 with frozen fits: linear={linear_prediction}, nonlinear={nonlinear_prediction}; exact gap={gap}')


if __name__ == '__main__':
    main()
