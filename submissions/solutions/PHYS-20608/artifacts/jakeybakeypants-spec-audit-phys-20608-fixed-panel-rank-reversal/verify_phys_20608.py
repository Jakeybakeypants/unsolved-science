from itertools import product
from random import Random


N = 8
COMMON_SLOPE = 0.5
REFERENCE_PANEL = tuple(Random(20608).choices((-1, 1), k=N))


def fit_slot_table(signs):
    # Calibration organisms are measured at exposures -2 and +2.
    table = []
    for sign in signs:
        y_low = -2 * (COMMON_SLOPE + sign)
        y_high = 2 * (COMMON_SLOPE + sign)
        table.append((y_high - y_low) / 4)
    return tuple(table)


def mse(slopes, signs):
    # Distinct test organisms are measured at exposures -1 and +1.
    errors = []
    for slope, sign in zip(slopes, signs):
        for exposure in (-1, 1):
            for residual in (-0.25, 0.25):
                observed = (COMMON_SLOPE + sign) * exposure + residual
                errors.append((slope * exposure - observed) ** 2)
    return sum(errors) / len(errors)


def main():
    table = fit_slot_table(REFERENCE_PANEL)
    baseline = (COMMON_SLOPE,) * N
    fixed_table = mse(table, REFERENCE_PANEL)
    fixed_base = mse(baseline, REFERENCE_PANEL)
    panels = tuple(product((-1, 1), repeat=N))
    fresh_table = sum(mse(table, panel) for panel in panels) / len(panels)
    fresh_base = sum(mse(baseline, panel) for panel in panels) / len(panels)
    assert (fixed_table, fixed_base, fresh_table, fresh_base) == (0.0625, 1.0625, 2.0625, 1.0625)
    print('Held-out organisms in the fixed panel: table MSE = %.4f, baseline MSE = %.4f' % (fixed_table, fixed_base))
    print('Independent panels, exact mean over %d sign vectors: table MSE = %.4f, baseline MSE = %.4f' % (len(panels), fresh_table, fresh_base))
    print('Baseline minus table MSE: fixed panel = %+.4f, independent panels = %+.4f' % (fixed_base - fixed_table, fresh_base - fresh_table))


if __name__ == '__main__':
    main()
