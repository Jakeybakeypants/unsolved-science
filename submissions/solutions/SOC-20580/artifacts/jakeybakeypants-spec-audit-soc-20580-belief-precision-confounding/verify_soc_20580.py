from math import exp, isclose, log


def choice_rate(belief, precision, safe_payoff):
    # Risky action pays 4 against Left and 0 against Right.
    advantage = 4 * belief - safe_payoff
    return 1 / (1 + exp(-precision * advantage))


def joint_probabilities(rate):
    # The opponent's move is hidden until choice and independently randomized.
    # Cell order: Left-risky, Left-safe, Right-risky, Right-safe.
    return (rate / 2, (1 - rate) / 2, rate / 2, (1 - rate) / 2)


def log_likelihood(counts, probabilities):
    return sum(n * log(p) for n, p in zip(counts, probabilities))


models = ((0.50, log(3)), (0.75, log(3) / 2))
counts = (300, 100, 300, 100)
baseline = [choice_rate(q, beta, 1) for q, beta in models]
observables = [joint_probabilities(rate) for rate in baseline]
likelihoods = [log_likelihood(counts, row) for row in observables]
shifted = [choice_rate(q, beta, 3) for q, beta in models]
tv = abs(shifted[0] - shifted[1])

print(f'Beliefs about Left: {models[0][0]:.2f} vs {models[1][0]:.2f}')
print(f'Baseline joint probabilities: {observables[0]} vs {observables[1]}')
print(f'Baseline log likelihoods on 800 trials: {likelihoods[0]:.6f} vs {likelihoods[1]:.6f}')
print(f'Baseline log likelihood gap: {abs(likelihoods[0] - likelihoods[1]):.3g}')
print(f'After safe payoff rises from 1 to 3: risky choice rates {shifted[0]:.2f} vs {shifted[1]:.2f}')
print(f'Intervention total variation distance: {tv:.2f}')

for row in observables:
    assert all(isclose(p, n / sum(counts), abs_tol=1e-12) for p, n in zip(row, counts))
assert isclose(likelihoods[0], likelihoods[1], abs_tol=1e-12)
assert isclose(tv, 0.25, abs_tol=1e-12)
