from random import Random
from statistics import mean


def make_units(repeats, seed):
    units = [(u, noise) for u in (0, 1) for noise in (-1, 1)] * repeats
    Random(seed).shuffle(units)
    return units


def make_world(units, effect):
    observed = []
    effects = []
    for latent_type, noise in units:
        treatment = latent_type
        factual_kwh = 10 - 2 * latent_type + noise
        y0 = factual_kwh - treatment * effect
        y1 = y0 + effect
        observed.append((treatment, y1 if treatment else y0))
        effects.append(y1 - y0)
    return observed, mean(effects)


def mse(rows, predict):
    return mean((y - predict(t)) ** 2 for t, y in rows)


def main():
    training_units = make_units(30, 20436)
    heldout_units = make_units(20, 9187)
    train_save, _ = make_world(training_units, -4)
    train_harm, _ = make_world(training_units, 4)
    test_save, ate_save = make_world(heldout_units, -4)
    test_harm, ate_harm = make_world(heldout_units, 4)
    assert train_save == train_harm and test_save == test_harm
    baseline = mean(y for _, y in train_save)
    by_arm = {t: mean(y for arm, y in train_save if arm == t) for t in (0, 1)}
    for label, rows, ate in [('saves energy', test_save, ate_save), ('increases energy', test_harm, ate_harm)]:
        base_loss = mse(rows, lambda t: baseline)
        arm_loss = mse(rows, by_arm.__getitem__)
        assert base_loss == 2 and arm_loss == 1
        print(f'{label}: baseline MSE={base_loss:g}, candidate MSE={arm_loss:g} kWh^2; true ATE={ate:+g} kWh')
    contrast = by_arm[1] - by_arm[0]
    lower_bound = abs(ate_harm - ate_save) / 2
    assert contrast == -2 and (ate_save, ate_harm) == (-4, 4)
    print(f'Identical observed rows: {len(train_save)} training and {len(test_save)} held-out')
    print(f'Observed arm contrast: {contrast:+g} kWh; causal effects have opposite signs')
    print(f'Any common point estimate from these observations has absolute error at least {lower_bound:g} kWh in one world')
    print('This is a test of the written criterion, not a run of the pending adapter.')


if __name__ == '__main__':
    main()
