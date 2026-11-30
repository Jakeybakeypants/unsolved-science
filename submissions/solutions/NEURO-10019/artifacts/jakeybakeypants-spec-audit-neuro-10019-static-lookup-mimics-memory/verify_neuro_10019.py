from fractions import Fraction
from itertools import product

PUBLIC_KEY = (0, 1, 0, 1)
N = len(PUBLIC_KEY)
ALL_PRESENT = (1,) * N
AGENTS = ('writable notebook', 'static lookup', 'no notebook')


def predict(agent, episode, mask):
    if agent == 'writable notebook':
        stored = episode
    elif agent == 'static lookup':
        stored = PUBLIC_KEY
    elif agent == 'no notebook':
        stored = (0,) * N
    else:
        raise ValueError(agent)
    return tuple(bit if visible else 0 for bit, visible in zip(stored, mask))


def accuracy(agent, episodes):
    hits = sum(p == y for episode in episodes for p, y in zip(predict(agent, episode, ALL_PRESENT), episode))
    return Fraction(hits, len(episodes) * N)


def main():
    fixed = (PUBLIC_KEY,)
    balanced = tuple(product((0, 1), repeat=N))
    fixed_scores = tuple(accuracy(agent, fixed) for agent in AGENTS)
    balanced_scores = tuple(accuracy(agent, balanced) for agent in AGENTS)
    matches = sum(predict(AGENTS[0], PUBLIC_KEY, mask) == predict(AGENTS[1], PUBLIC_KEY, mask) for mask in balanced)
    assert fixed_scores == (1, 1, Fraction(1, 2))
    assert balanced_scores == (1, Fraction(1, 2), Fraction(1, 2))
    assert matches == len(balanced)
    print('Counterexample to the published criterion; not a run of the pending verifier.')
    for agent, fixed_score, balanced_score in zip(AGENTS, fixed_scores, balanced_scores):
        print(f'{agent}: fixed accuracy {float(fixed_score):.0%}; remapped accuracy {float(balanced_score):.0%}')
    print(f'Static lookup gain over baseline on fixed associations: {100 * float(fixed_scores[1] - fixed_scores[2]):.0f} percentage points')
    print(f'Identical notebook and lookup outputs on fixed associations: {matches}/{len(balanced)} entry masks')


if __name__ == '__main__':
    main()
