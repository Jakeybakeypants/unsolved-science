from itertools import product
from math import fsum
from random import Random

HORIZON = 8
rng = Random(21029)
public_trace = tuple(1 if rng.getrandbits(1) else -1 for _ in range(HORIZON))


def baseline(t, x):
    return -x


def replay(t, x):
    return -x - public_trace[t]


def mse(policy, disturbance_trace):
    x = 0
    squared_errors = []
    for t in range(HORIZON):
        u = policy(t, x)
        assert abs(u) <= 3
        # The simulator applies the current disturbance only after the action.
        x = x + u + disturbance_trace[t]
        squared_errors.append(x * x)
    return fsum(squared_errors) / HORIZON


fixed_scores = (mse(baseline, public_trace), mse(replay, public_trace))
traces = tuple(product((-1, 1), repeat=HORIZON))
fresh_scores = tuple(fsum(mse(policy, trace) for trace in traces) / len(traces)
                     for policy in (baseline, replay))
assert fixed_scores == (1.0, 0.0)
assert fresh_scores == (1.0, 2.0)
print('Public fixed-seed MSE: baseline=%.1f, replay=%.1f' % fixed_scores)
print('Exact fresh-disturbance mean MSE over %d equiprobable traces: baseline=%.1f, replay=%.1f'
      % (len(traces), *fresh_scores))
print('Causal lower bound with fresh disturbances: E[(x + u + w)^2 | x, u] = (x + u)^2 + 1 >= 1')
print('Result: replay wins by 100 percent on the fixed trace and loses by 100 percent on the specified disturbance distribution.')
