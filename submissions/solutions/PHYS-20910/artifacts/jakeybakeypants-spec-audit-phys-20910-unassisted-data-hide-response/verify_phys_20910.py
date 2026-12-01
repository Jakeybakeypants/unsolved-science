from fractions import Fraction as F


def trial(demands, assist, penalty):
    rows = []
    for demand in demands:
        device = assist * demand
        human = demand - device
        cost = human ** 2 + penalty * device ** 2
        rows.append((demand, human, device, cost))
    return rows


def score(demands, assist, penalty):
    return sum(row[3] for row in trial(demands, assist, penalty)) / sum(d ** 2 for d in demands)


def main():
    demands = tuple(F(i) for i in (2, 5, 8, 5, 2, -2, -5, -8, -5, -2))
    low, high = F(1, 9), F(9)
    baseline_low = trial(demands, F(0), low)
    baseline_high = trial(demands, F(0), high)
    assert baseline_low == baseline_high
    print(f'Identical unassisted records: {len(demands)} phases, max field difference = 0')

    # For normalized cost (1 - a)^2 + k*a^2, the optimum is 1/(1 + k).
    best_low, best_high = (1 / (1 + k) for k in (low, high))
    simulated = score(demands, best_low, low)
    alternative = score(demands, best_low, high)
    assert (best_low, best_high) == (F(9, 10), F(1, 10))
    assert (simulated, alternative) == (F(1, 10), F(73, 10))
    print(f'Optimal assist fractions: {float(best_low):.2f} versus {float(best_high):.2f}')
    print(f'Baseline-normalized cost of the simulator-selected policy: {float(simulated):.2f} in the simulator, {float(alternative):.2f} in the indistinguishable alternative')

    # Excess costs are A*(a - best_low)^2 and B*(a - best_high)^2.
    # Their 3:1 weighted average is a quadratic whose minimum occurs at a_star.
    A, B = 1 + low, 1 + high
    weight = F(3, 4)
    a_star = (weight * A * best_low + (1 - weight) * B * best_high) / (weight * A + (1 - weight) * B)
    regrets = tuple(score(demands, a_star, k) - score(demands, best, k) for k, best in ((low, best_low), (high, best_high)))
    lower_bound = weight * regrets[0] + (1 - weight) * regrets[1]
    assert a_star == F(3, 10)
    assert regrets == (F(2, 5), F(2, 5)) and lower_bound == max(regrets)
    print(f'Exact minimax excess cost: {float(lower_bound):.2f} of baseline cost, attained at assist fraction {float(a_star):.2f}')


if __name__ == '__main__':
    main()
