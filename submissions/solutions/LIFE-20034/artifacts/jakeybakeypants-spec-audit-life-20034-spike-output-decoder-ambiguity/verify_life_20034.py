def simulate(initial, arcs, output):
    """Zero-delay spiking P system: each nonempty neuron consumes one spike and fires once per tick."""
    stock = list(initial)
    ticks = []
    t = 0
    while any(stock):
        firing = [n > 0 for n in stock]
        if firing[output]:
            ticks.append(t)
        # Spikes sent at tick t are available to recipients at tick t + 1.
        next_stock = [n - int(f) for n, f in zip(stock, firing)]
        for source, target in arcs:
            next_stock[target] += int(firing[source])
        stock = next_stock
        t += 1
    return ticks


def decode(ticks):
    return len(ticks), ticks[1] - ticks[0]


def main():
    target = 2
    trace_a = simulate((2,), (), 0)
    trace_b = simulate((10000, 0, 1), ((0, 1), (1, 2)), 2)
    assert trace_a == [0, 1]
    assert trace_b == [0] + list(range(2, 10002))
    count_a, gap_a = decode(trace_a)
    count_b, gap_b = decode(trace_b)
    assert (count_a == target, count_b == target) == (True, False)
    assert (gap_a == target, gap_b == target) == (False, True)
    print(f'Illustrative exact numeric target: {target}')
    for name, trace, count, gap in [('A', trace_a, count_a, gap_a), ('B', trace_b, count_b, gap_b)]:
        print(f'{name}: first two output ticks={trace[:2]}, total count={count}, first-pair gap={gap}')
        print(f'   count error={abs(count - target)}, gap error={abs(gap - target)}')
    print('Count decoder accepts only A; first-pair interval decoder accepts only B.')
    print('These are specification-level verdicts, not results from a deployed verifier.')


if __name__ == '__main__':
    main()
