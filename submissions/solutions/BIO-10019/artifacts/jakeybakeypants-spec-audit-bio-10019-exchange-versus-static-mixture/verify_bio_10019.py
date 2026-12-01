from fractions import Fraction as F


def audit(label, switch):
    initial = (F(1, 2), F(1, 2))
    snapshot = initial
    same = F(1)
    for lag in range(9):
        assert snapshot == initial
        snapshot = (
            (1 - switch) * snapshot[0] + switch * snapshot[1],
            switch * snapshot[0] + (1 - switch) * snapshot[1],
        )
        if lag < 8:
            same = (1 - switch) * same + switch * (1 - same)
    activity = initial[0] + 3 * initial[1]
    lag_disagreement = 1 - same
    print(f'{label}: snapshot probabilities={tuple(map(str, initial))}; mean activity={activity}; same-molecule disagreement at lag 8={lag_disagreement}')
    return initial, activity, lag_disagreement


static = audit('Static mixture', F(0))
exchange = audit('Conformational exchange', F(1, 4))
assert static[:2] == exchange[:2]
assert static[2] == 0 and exchange[2] == F(255, 512)
print('PROOF: Exact agreement on every unpaired snapshot distribution and bulk mean activity; lag-8 disagreement differs by 255/512.')
