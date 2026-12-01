from fractions import Fraction as F

START = (F(1, 2), F(1, 2))
GROWTH = F(9, 8)
STOP = F(3, 4)
RESUME = F(13, 16)


def step(state, on, p):
    sensitive, resistant = state
    if on:
        return sensitive / 2, resistant
    return GROWTH * (sensitive + p * resistant), GROWTH * (1 - p) * resistant


def run(p, n, mode):
    state = START
    on = mode != 'off'
    actions = []
    totals = [sum(state)]
    for _ in range(n):
        actions.append(int(on))
        state = step(state, on, p)
        total = sum(state)
        totals.append(total)
        if mode == 'adaptive':
            if on and total <= STOP:
                on = False
            elif not on and total >= RESUME:
                on = True
    return tuple(actions), totals


def main():
    low, high = F(1, 8), F(3, 4)
    n = 12
    for mode in ('on', 'off'):
        first = run(low, n, mode)[1]
        second = run(high, n, mode)[1]
        if mode == 'on':
            expected = [F(1, 2) + F(1, 2) ** (t + 1) for t in range(n + 1)]
        else:
            expected = [GROWTH ** t for t in range(n + 1)]
            for p in (low, high):
                assert all(sum(step(basis, False, p)) == GROWTH for basis in ((F(1), F(0)), (F(0), F(1))))
        assert first == second == expected
        print(f'Always {mode}: {n + 1} exact burden observations per model; max difference = {max(abs(a - b) for a, b in zip(first, second))}')
    control = run(low, 3, 'on')[1][-1]
    assert control == F(9, 16)
    endpoints = []
    for p in (low, F(1, 2), high):
        actions, totals = run(p, 3, 'adaptive')
        assert actions == (1, 0, 1)
        assert totals[:3] == [F(1), F(3, 4), F(27, 32)]
        endpoint = totals[-1]
        assert endpoint == F(45, 64) - F(9, 32) * p
        endpoints.append(endpoint)
        print(f'p={p}: actions={actions}; adaptive={endpoint}; continuous={control}; adaptive minus continuous={endpoint - control}')
    assert endpoints[0] > control == endpoints[1] > endpoints[2]
    print('Exact ranking reversal despite identical constant-treatment and no-treatment burden trajectories.')


if __name__ == '__main__':
    main()
