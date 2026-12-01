from random import Random

PRICE = 100
CAP = 80


def simulate(slope, market_size):
    intercept = PRICE + slope * market_size
    marginal_cost = PRICE - slope * market_size
    quantity = (intercept - marginal_cost) / (2 * slope)
    price = intercept - slope * quantity
    # Below the demand kink, the cap fixes price. Above it,
    # uncapped profit is already decreasing because quantity exceeds its optimum.
    kink = (intercept - CAP) / slope
    capped_quantity = 0 if CAP < marginal_cost else max(quantity, kink)

    def surplus(q):
        return (intercept - marginal_cost) * q - slope * q * q / 2

    return (price, quantity), surplus(capped_quantity) - surplus(quantity)


def mse(prediction, truth):
    return sum((p - y) ** 2 for p, y in zip(prediction, truth)) / len(truth)


rng = Random(20018)
sizes = [rng.choice((9, 10, 11)) for _ in range(256)]
world_a = [simulate(1, q) for q in sizes]
world_b = [simulate(4, q) for q in sizes]
observed_a, effects_a = zip(*world_a)
observed_b, effects_b = zip(*world_b)
zero = [0] * len(sizes)
assert observed_a == observed_b
assert all(a < 0 < b for a, b in zip(effects_a, effects_b))
print(f'Identical pre-policy price and quantity: {len(sizes)}/{len(sizes)} markets')
print(f'Cap surplus change in world A: {min(effects_a):.1f} to {max(effects_a):.1f}')
print(f'Cap surplus change in world B: {min(effects_b):.1f} to {max(effects_b):.1f}')
for label, truth, rival in [('A', effects_a, effects_b), ('B', effects_b, effects_a)]:
    own_loss = mse(truth, truth)
    baseline_loss = mse(zero, truth)
    rival_loss = mse(rival, truth)
    assert own_loss < baseline_loss < rival_loss
    print(f'Labels from world {label}: own-model MSE={own_loss:.1f}, zero-baseline MSE={baseline_loss:.1f}, rival-model MSE={rival_loss:.1f}')
