def outcome(germany, year, strategy_effect, other_shift):
    post = int(year >= 2021)
    strategy = germany * post
    concurrent_shift = germany * post
    return 40 + 5 * germany + 2 * (year - 2021) + 3 * post + strategy_effect * strategy + other_shift * concurrent_shift


def panel(strategy_effect, other_shift):
    return {(g, y): outcome(g, y, strategy_effect, other_shift)
            for g in (0, 1) for y in range(2017, 2024)}


def gap(data, year):
    return data[1, year] - data[0, year]


def strategy_effect_at_2021(effect, other_shift):
    observed = outcome(1, 2021, effect, other_shift)
    # Turn off only the strategy, keeping the concurrent shift in place.
    no_strategy = 40 + 5 + 3 + other_shift
    return observed - no_strategy


world_a = (12, 0)
world_b = (-8, 20)
a, b = panel(*world_a), panel(*world_b)
max_difference = max(abs(a[key] - b[key]) for key in a)
pre_placebos = [gap(a, y) - gap(a, y - 1) for y in range(2018, 2021)]
post_did = [gap(a, y) - gap(a, 2020) for y in range(2021, 2024)]
effects = [strategy_effect_at_2021(*world) for world in (world_a, world_b)]
assert a == b and max_difference == 0
assert pre_placebos == [0, 0, 0] and post_did == [12, 12, 12]
assert effects == [12, -8]
print(f'Synthetic FRG/comparison panel: {len(a)} identical observations; maximum difference = {max_difference}')
print(f'Pre-period placebo differences-in-differences: {pre_placebos}')
print(f'Post-period differences-in-differences in both worlds: {post_did}')
print(f'FRG strategy effects with the concurrent shift held fixed: {effects} points')
print('Identical observable evidence supports opposite causal signs unless the concurrent shift is restricted.')
