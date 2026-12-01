from fractions import Fraction


def accuracy(actions, labels):
    return Fraction(sum(a == y for a, y in zip(actions, labels, strict=True)), len(labels))


def main():
    # Each group gives its count, occupancy, desired activation, and noisy request cue.
    groups = [(90, 1, 1, 1), (10, 1, 1, 0), (40, 1, 0, 1),
              (360, 1, 0, 0), (500, 0, 0, 0)]
    trace = [(occupied, desired, cue) for count, occupied, desired, cue in groups
             for _ in range(count)]
    occupancy, intent, cue = zip(*trace, strict=True)
    baseline = cue
    candidate = occupancy

    proxy_base, proxy_candidate = (accuracy(a, occupancy) for a in (baseline, candidate))
    intent_base, intent_candidate = (accuracy(a, intent) for a in (baseline, candidate))
    unwanted_base, unwanted_candidate = (
        sum(a == 1 and y == 0 for a, y in zip(actions, intent, strict=True))
        for actions in (baseline, candidate)
    )
    assert (proxy_base, proxy_candidate) == (Fraction(63, 100), Fraction(1))
    assert (intent_base, intent_candidate) == (Fraction(95, 100), Fraction(60, 100))
    assert (unwanted_base, unwanted_candidate) == (40, 400)
    print(f'Trace: {len(trace)} decision intervals; same baseline and actions under both scores')
    print(f'Occupancy agreement: baseline={float(proxy_base):.1%}, candidate={float(proxy_candidate):.1%}')
    print(f'User-intent agreement: baseline={float(intent_base):.1%}, candidate={float(intent_candidate):.1%}')
    print(f'Unwanted activations: baseline={unwanted_base}, candidate={unwanted_candidate}')
    print('Strict baseline comparison: candidate passes on occupancy and fails on user intent.')


if __name__ == '__main__':
    main()
