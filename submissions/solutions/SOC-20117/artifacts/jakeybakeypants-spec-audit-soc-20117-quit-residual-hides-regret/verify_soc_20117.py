from fractions import Fraction as F

# Actions 0 and 1 mean continue and quit, respectively.
# Joint continuation repeats the game; if play never stops, payoff is zero.
terminal = {(1, 0): (1, 2), (0, 1): (2, 1), (1, 1): (1, 1)}
epsilon = F(1, 1000)

for denominator in (1000, 1000000, 1000000000):
    p = F(1, denominator)
    prob = (1 - p, p)
    reach_terminal = 1 - prob[0] ** 2
    for player in (0, 1):
        value = sum(prob[a] * prob[b] * rewards[player]
                    for (a, b), rewards in terminal.items()) / reach_terminal
        first_action_values = []
        for action in (0, 1):
            total = F(0)
            for other in (0, 1):
                pair = (action, other) if player == 0 else (other, action)
                continuation_or_reward = value if pair == (0, 0) else terminal[pair][player]
                total += prob[other] * continuation_or_reward
            first_action_values.append(total)
        local_gap = max(first_action_values) - value
        payoff_cap = max(rewards[player] for rewards in terminal.values())
        wait_reward = terminal[(0, 1) if player == 0 else (1, 0)][player]
        assert wait_reward == payoff_cap == 2
        # Always continuing attains the cap because the opponent eventually quits with probability one.
        global_gap = wait_reward - value
        assert local_gap == p / (2 - p)
        assert global_gap == 1 / (2 - p)
        assert local_gap < epsilon < F(1, 2) < global_gap
        print(f'p={float(p):.1e} player={player + 1} one_step_gain={float(local_gap):.9g} exact_regret={float(global_gap):.9g} ratio={global_gap / local_gap}')

print('At tolerance 0.001, the one-step screen accepts every profile; the full equilibrium check rejects every profile.')
