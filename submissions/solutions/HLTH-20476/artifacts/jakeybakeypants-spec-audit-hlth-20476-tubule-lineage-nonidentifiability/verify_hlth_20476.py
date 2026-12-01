from fractions import Fraction


def simulate(survivor_cells_per_step):
    surviving = [40 + survivor_cells_per_step * t for t in range(7)]
    other = [(10 - survivor_cells_per_step) * t for t in range(7)]
    totals = [a + b for a, b in zip(surviving, other)]
    added = totals[-1] - totals[0]
    survivor_share = Fraction(surviving[-1] - surviving[0], added)
    return totals, survivor_share


def squared_error(prediction, observation):
    return sum((p - y) ** 2 for p, y in zip(prediction, observation))


def main():
    observed = [40, 50, 60, 70, 80, 90, 100]
    baseline = [40] * len(observed)
    model_a, share_a = simulate(1)
    model_b, share_b = simulate(9)
    baseline_loss = squared_error(baseline, observed)
    loss_a = squared_error(model_a, observed)
    loss_b = squared_error(model_b, observed)
    deficit_recovered = Fraction(observed[-1] - observed[0], 120 - observed[0])
    gap = abs(share_a - share_b)
    lower_bound = gap / 2
    assert model_a == model_b == observed
    assert loss_a == loss_b == 0 < baseline_loss == 9100
    assert deficit_recovered == Fraction(3, 4)
    assert share_a == Fraction(1, 10) and share_b == Fraction(9, 10)
    assert lower_bound == Fraction(2, 5)
    print(f'Identical aggregate cell counts: {observed}')
    print(f'Deficit recovered: {deficit_recovered:.0%} of the initial 80-cell deficit')
    print(f'Aggregate squared error: baseline={baseline_loss}, A={loss_a}, B={loss_b}')
    print(f'Surviving-lineage share of added cells: A={share_a:.0%}, B={share_b:.0%}')
    print(f'At least one world incurs {100 * lower_bound} percentage points of error for any common point estimate from the aggregate counts.')


if __name__ == '__main__':
    main()
