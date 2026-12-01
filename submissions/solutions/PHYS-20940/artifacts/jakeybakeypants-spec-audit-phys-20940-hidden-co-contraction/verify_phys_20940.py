from math import fsum, isclose, sin, tau


def main():
    demand = [20.0 + 5.0 * sin(tau * i / 120) for i in range(120)]
    baseline = fsum(d * d for d in demand) / len(demand)
    max_residual = 0.0
    max_net_difference = 0.0
    scores = []
    for i in range(101):
        s = i / 100
        cost_a, cost_b = [], []
        for d in demand:
            assist = s * d
            ext_a, flex_a = d - assist, 0.0
            ext_b, flex_b = d, assist
            assert min(ext_a, flex_a, ext_b, flex_b) >= 0.0
            net_a = ext_a - flex_a + assist
            net_b = ext_b - flex_b + assist
            max_residual = max(max_residual, abs(net_a - d), abs(net_b - d))
            max_net_difference = max(max_net_difference, abs(net_a - net_b))
            cost_a.append(ext_a ** 2 + flex_a ** 2)
            cost_b.append(ext_b ** 2 + flex_b ** 2)
        scores.append((fsum(cost_a) / len(demand) / baseline,
                       fsum(cost_b) / len(demand) / baseline))

    best_a = min(range(len(scores)), key=lambda i: scores[i][0])
    best_b = min(range(len(scores)), key=lambda i: scores[i][1])
    oracle_a, oracle_b = scores[best_a][0], scores[best_b][1]
    regret, index = min((max(a - oracle_a, b - oracle_b), i)
                        for i, (a, b) in enumerate(scores))
    assert max_residual < 1e-12 and max_net_difference < 1e-12
    assert scores[0] == (1.0, 1.0)
    assert (best_a, best_b) == (100, 0)
    assert scores[100][0] == 0.0 and isclose(scores[100][1], 2.0)
    assert index == 50 and isclose(regret, 0.25)
    print(f'Maximum torque-balance residual: {max_residual:.3g} N m')
    print(f'Maximum between-model net torque difference: {max_net_difference:.3g} N m')
    print('Unassisted muscle torques are identical; motor torque is identical at every matched command.')
    print(f'Optimal assistance fractions: A={best_a / 100:.2f}, B={best_b / 100:.2f}')
    print(f'Full assistance, effort relative to baseline: A={scores[100][0]:.2f}, B={scores[100][1]:.2f}')
    print('For every continuous s in [0, 1], normalized regrets are (1-s)^2 and s^2.')
    print(f'Minimum worst-case regret: {regret:.2%} of baseline effort at s={index / 100:.2f}')


if __name__ == '__main__':
    main()
