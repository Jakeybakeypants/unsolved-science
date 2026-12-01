def reference(n):
    return 1


def alternative(n, cutoff):
    if n <= cutoff:
        return 1
    return 1 + (1 << (n - cutoff - 1))


def residual(sequence, n, cutoff):
    return (n - cutoff) * (sequence(n + 1) - 2 * sequence(n) + 1)


def main():
    cutoff = 128
    last_checked = 512

    def candidate(n):
        return alternative(n, cutoff)

    assert all(reference(n) == candidate(n) for n in range(1, cutoff + 1))
    assert reference(cutoff + 1) == 1
    assert candidate(cutoff + 1) == 2
    for sequence in (reference, candidate):
        assert all(residual(sequence, n, cutoff) == 0 for n in range(1, last_checked + 1))

    assert cutoff - cutoff == 0
    assert candidate(cutoff + 1) - 2 * candidate(cutoff) + 1 == 1
    for n in range(cutoff + 1, last_checked + 2):
        power = 1 << (n - cutoff - 1)
        assert power <= candidate(n) <= 2 * power
    assert candidate(last_checked) - 1 == 1 << (last_checked - cutoff - 1)

    print(f'Identical initial values at indices 1 through {cutoff}.')
    print(f'Both sequences have zero exact residuals at indices 1 through {last_checked}.')
    print(f'At index {cutoff + 1}, the values are 1 and 2, and the recurrence imposes no constraint.')
    print(f'At index {last_checked}, the values are 1 and 1 + 2**{last_checked - cutoff - 1}.')
    print('Exact limiting nth-root growth rates are 1 and 2.')
    print('For every n above the cutoff, the alternative is bounded between 2**(n-cutoff-1) and 2**(n-cutoff).')


if __name__ == '__main__':
    main()
