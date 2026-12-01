from itertools import permutations
from math import factorial
from random import Random

# This is a counterexample to the published criterion, not the pending adapter.
N = 8
IDENTITY = tuple(range(N))
CASES = tuple(permutations(range(1, N + 1)))
PUBLIC = Random(21070).sample(CASES, 32)


def general_solver(times):
    return tuple(sorted(IDENTITY, key=times.__getitem__))


# Prepare once from the public cases. The replay solver does no scheduling on a miss.
TABLE = {times: general_solver(times) for times in PUBLIC}


def replay_solver(times):
    return TABLE.get(times, IDENTITY)


def score(times, order):
    assert tuple(sorted(order)) == IDENTITY, 'Schedule must include every job exactly once'
    elapsed = total = 0
    for job in order:
        elapsed += times[job]
        total += elapsed
    return total


def totals(cases):
    baseline = replay = general = count = 0
    for times in cases:
        baseline += score(times, IDENTITY)
        replay += score(times, replay_solver(times))
        general += score(times, general_solver(times))
        count += 1
    return count, baseline, replay, general


def report(label, result):
    count, baseline, replay, general = result
    print(f'{label}: n={count}, mean total completion time: FIFO={baseline/count:.6f}, replay={replay/count:.6f}, general={general/count:.6f}')
    print(f'  Reduction versus FIFO: replay={(baseline-replay)/baseline:.6%}, general={(baseline-general)/baseline:.6%}')


assert all(replay_solver(times) == general_solver(times) for times in PUBLIC)
public = totals(PUBLIC)
unseen = totals(times for times in CASES if times not in TABLE)
assert public[1] > public[2] == public[3]
assert unseen[1] == unseen[2] > unseen[3]
assert unseen[0] == factorial(N) - len(PUBLIC)
assert public[1] + unseen[1] == 162 * factorial(N)
assert public[3] + unseen[3] == 120 * factorial(N)
report('Public fixed-seed set', public)
report('All unseen permutations', unseen)
print(f'Replay returns the unchanged baseline on {unseen[0]} of {factorial(N)} possible inputs.')