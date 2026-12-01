from math import fsum, isclose
from random import Random

N = 64
PUBLIC_SEED = 21226
PENALTY = 0.25


def disturbance_tape(seed):
    rng = Random(seed)
    return tuple(1 if rng.getrandbits(1) else -1 for _ in range(N))


def loss(action, shock):
    residual = shock - action
    return residual * residual + PENALTY * action * action


def replay_score(policy, shocks):
    return fsum(loss(policy(t), shock) for t, shock in enumerate(shocks)) / N


def independent_score(policy):
    # Exact marginalization over both equally likely unseen signs at every step.
    return fsum((loss(policy(t), -1) + loss(policy(t), 1)) / 2 for t in range(N)) / N


public_tape = disturbance_tape(PUBLIC_SEED)
# Construct the submitted action table once, before the scored rollout.
action_table = tuple(shock / (1 + PENALTY) for shock in public_tape)


def lookup_policy(t):
    return action_table[t]


def baseline(t):
    return 0.0


public_base = replay_score(baseline, public_tape)
public_lookup = replay_score(lookup_policy, public_tape)
fresh_base = independent_score(baseline)
fresh_lookup = independent_score(lookup_policy)
assert max(map(abs, action_table)) <= 1
assert isclose(public_base, 1.0) and isclose(public_lookup, 0.2)
assert isclose(fresh_base, 1.0) and isclose(fresh_lookup, 1.8)
print(f'Public fixed-seed loss: baseline={public_base:.3f}, lookup={public_lookup:.3f}')
print(f'Independent-shock expected loss: baseline={fresh_base:.3f}, lookup={fresh_lookup:.3f}')
print('Causal lower bound: E[loss | action=u, past] = 1 + 1.25*u^2 >= 1')
print('The lookup appears 80% better on public replay but is 80% worse on unseen shocks.')
