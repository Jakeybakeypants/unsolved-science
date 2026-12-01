from fractions import Fraction


def trajectory(a, b, gain, steps=8):
    states = [Fraction(256)]
    for _ in range(steps):
        control = -gain * states[-1]
        states.append(a * states[-1] + b * control)
    controls = [-gain * state for state in states[:-1]]
    return states, controls


def main():
    first = (Fraction(3, 4), Fraction(1, 4))
    second = (Fraction(3, 2), Fraction(1))
    states, controls = trajectory(*first, gain=1)
    residuals = [
        next_state - second[0] * state - second[1] * control
        for state, control, next_state in zip(states, controls, states[1:])
    ]
    assert all(residual == 0 for residual in residuals)
    assert trajectory(*second, gain=1) == (states, controls)
    gram_diagonal = sum(state * state for state in states[:-1])
    gram_cross = sum(state * control for state, control in zip(states, controls))
    gram_other = sum(control * control for control in controls)
    determinant = gram_diagonal * gram_other - gram_cross**2
    assert gram_diagonal > 0 and determinant == 0
    first_open, _ = trajectory(*first, gain=0)
    second_open, _ = trajectory(*second, gain=0)
    gap = second_open[-1] - first_open[-1]
    assert abs(first[0]) < 1 < abs(second[0])
    assert gap > 0
    print(f'Maximum exact residual for alternate plant: {max(map(abs, residuals))}')
    print(f'Regressor Gram determinant: {determinant} (rank 1 of 2)')
    print(f'Open-loop poles: {first[0]} and {second[0]}')
    print(f'Open-loop states at step 8: {first_open[-1]} and {second_open[-1]}')
    print(f'Exact open-loop prediction gap: {gap}')


if __name__ == '__main__':
    main()
