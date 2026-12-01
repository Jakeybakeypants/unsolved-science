def correctness_trace(data, trigger, relapse):
    # States 0 and 2 output all natural numbers. With relapse enabled,
    # state 1 outputs the positive integers, omitting 0 from the target.
    state = 0
    trace = [1]
    for datum in data:
        if state == 0 and datum == trigger:
            state = 1
        elif state == 1:
            state = 2
        trace.append(int(not relapse or state != 1))
    return trace


def u_shapes(trace):
    return sum(a == 1 and b == 0 and c == 1 for a, b, c in zip(trace, trace[1:], trace[2:]))


def main():
    # The infinite presentation is 0, 1, 2, and so on, for target N.
    for horizon in (32, 4096, 65536):
        trigger = horizon
        baseline = correctness_trace(range(horizon + 2), trigger, False)
        candidate = correctness_trace(range(horizon + 2), trigger, True)
        checked = candidate[:horizon + 1]
        disagreements = sum(a != b for a, b in zip(baseline, checked))
        assert disagreements == 0
        assert u_shapes(checked) == u_shapes(baseline) == 0
        assert u_shapes(candidate) == 1
        assert candidate[horizon:] == [1, 0, 1]
        print(f'{horizon} observations, 3 states per learner, {disagreements} exact prefix disagreements')
        print(f'  Checked U-shapes: {u_shapes(checked)}. Extended U-shapes: {u_shapes(candidate)}. First wrong step: {horizon + 1}.')


if __name__ == '__main__':
    main()
