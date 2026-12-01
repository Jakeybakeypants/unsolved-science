from fractions import Fraction
from itertools import product

BITS = (0, 1)
# Goal is the requested handover station; frame is an independent camera bit.
# Both worlds have the same goals and final frames. Only the earlier cue differs.
rows = tuple(product(BITS, repeat=2))


def exact_score(actions):
    assert len(actions) == len(rows)
    return Fraction(sum(action == goal for action, (goal, frame) in zip(actions, rows)), len(rows))


def best_observable_score(history):
    keys = tuple(sorted(set(history)))
    scores = []
    for choices in product(BITS, repeat=len(keys)):
        policy = dict(zip(keys, choices))
        scores.append(exact_score(tuple(policy[key] for key in history)))
    return max(scores), len(scores)


# A row-wise exact outcome check accepts the oracle in either world.
oracle = tuple(goal for goal, frame in rows)
score = exact_score(oracle)
print(f'Exact outcome-only check: {score} (required: 1; accepts: {score == 1})')

blind = tuple((0, frame) for goal, frame in rows)
informative = tuple((goal, frame) for goal, frame in rows)
blind_best, blind_count = best_observable_score(blind)
informative_best, informative_count = best_observable_score(informative)
print(f'Uninformative cue: best deployable score {blind_best} over {blind_count} observable policies')
print(f'Informative cue: best deployable score {informative_best} over {informative_count} observable policies')
for key in sorted(set(blind)):
    goals = [goal for (goal, frame), obs in zip(rows, blind) if obs == key]
    assert sorted(goals) == [0, 1]
    print(f'Identical blind history {key} requires both actions {sorted(goals)}')
print(f'Oracle-to-deployable gap in the blind world: {score - blind_best}')
assert (score, blind_best, informative_best) == (1, Fraction(1, 2), 1)
# In each blind observation class the two goals are equally likely, so
# randomization also yields one half: choosing 0 with probability p gives
# conditional success (p + (1 - p)) / 2 for every p.
