from fractions import Fraction


def certify(reward, actions, gamma):
    # Every action returns to the same state.
    value = max(reward[a] for a in actions) / (1 - gamma)
    q = {a: reward[a] + gamma * value for a in actions}
    residual = abs(value - max(q.values()))
    winners = tuple(a for a in actions if q[a] == value)
    assert residual == 0 and len(winners) == 1
    return value, winners[0], residual


def main():
    gamma = Fraction(1, 2)
    full = ('A', 'B', 'C')
    masked = ('B', 'C')
    worlds = (dict(zip(full, (3, 2, 0))), dict(zip(full, (3, 0, 2))))
    baseline = [certify(r, full, gamma) for r in worlds]
    transfer = [certify(r, masked, gamma) for r in worlds]
    assert baseline == [(6, 'A', 0), (6, 'A', 0)]
    assert transfer == [(4, 'B', 0), (4, 'C', 0)]
    demos = ('A',) * 100
    for i, (r, base, heldout) in enumerate(zip(worlds, baseline, transfer), 1):
        likelihood = int(all(a == base[1] for a in demos))
        gap = r['B'] - r['C']
        assert likelihood == 1 and gap == (2 if i == 1 else -2)
        print(f'World {i}: V={base[0]}, Bellman residual={base[2]}, likelihood for 100 actions={likelihood}')
        print(f'  Without A: V={heldout[0]}, unique optimum={heldout[1]}, reward(B)-reward(C)={gap}')
    # Columns are predictions B and C; rows are the two indistinguishable worlds.
    errors = [[int(a != result[1]) for a in masked] for result in transfer]
    assert errors == [[0, 1], [1, 0]]
    # A shared probability p of predicting B gives errors 1-p and p.
    p = Fraction(1, 2)
    assert (1 - p) + p == 1 and max(1 - p, p) == p
    print(f'Prediction error matrix: {errors}; exact minimax error={p}')


if __name__ == '__main__':
    main()
