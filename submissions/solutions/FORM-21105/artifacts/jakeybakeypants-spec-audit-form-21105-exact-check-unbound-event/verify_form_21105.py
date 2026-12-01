from collections import defaultdict
from fractions import Fraction as Q


def transitions(state, horizon, tail):
    if state == 'start':
        return [('goal', Q(1, 4)), (1, Q(3, 4))]
    if state in ('goal', 'dead'):
        return [(state, Q(1))]
    if state < horizon:
        return [(state + 1, Q(1))]
    return [('goal', tail), ('dead', 1 - tail)]


def advance(law, horizon, tail):
    result = defaultdict(Q)
    for state, mass in law.items():
        for dest, weight in transitions(state, horizon, tail):
            if weight:
                result[dest] += mass * weight
    assert sum(result.values()) == 1
    return dict(result)


def run(horizon):
    tails = (Q(0), Q(1, 2), Q(1))
    laws = [{'start': Q(1)} for tail in tails]
    for step in range(1, horizon + 1):
        laws = [advance(law, horizon, tail) for law, tail in zip(laws, tails)]
        assert laws[0] == laws[1] == laws[2]
        assert laws[0] == {'goal': Q(1, 4), step: Q(3, 4)}
    certificate = laws[0]['goal']
    final = [advance(law, horizon, tail) for law, tail in zip(laws, tails)]
    assert all(set(law) <= {'goal', 'dead'} for law in final)
    eventual = [law['goal'] for law in final]
    assert eventual == [Q(1, 4), Q(5, 8), Q(1)]
    assert eventual[-1] - certificate == Q(3, 4)
    print(f'H={horizon}: identical exact prefix laws; P(hit by H)={certificate}')
    print('P(ever hit) for the three chains:', ', '.join(map(str, eventual)))
    print(f'On the last chain the same certificate is exact for one event and wrong by {eventual[-1] - certificate} for the other.')


if __name__ == '__main__':
    for horizon in (8, 64, 256):
        run(horizon)
