def make_cases(indices):
    # Synthetic geological proxy with a threshold at zero.
    return tuple((sign * index, int(sign > 0)) for index in indices for sign in (-1, 1))


def accuracy(predict, cases):
    return sum(predict(proxy) == label for proxy, label in cases) / len(cases)


def main():
    public_cases = make_cases(range(2, 257, 2))
    heldout_cases = make_cases(range(1, 256, 2))
    public_answers = dict(public_cases)
    assert len(public_cases) == len(heldout_cases) == 256
    assert public_answers.keys().isdisjoint(proxy for proxy, _ in heldout_cases)

    def baseline(proxy):
        return 0

    def lookup(proxy):
        return public_answers.get(proxy, 0)

    def threshold(proxy):
        return int(proxy > 0)

    public_baseline = accuracy(baseline, public_cases)
    public_lookup = accuracy(lookup, public_cases)
    heldout_baseline = accuracy(baseline, heldout_cases)
    heldout_lookup = accuracy(lookup, heldout_cases)
    assert public_lookup == accuracy(lookup, public_cases) == 1.0
    assert public_baseline == heldout_baseline == heldout_lookup == 0.5
    assert accuracy(threshold, public_cases) == accuracy(threshold, heldout_cases) == 1.0
    print('Synthetic test of a public fixed-suite scoring rule')
    print(f'Public suite (256 cases): lookup {public_lookup:.1%}, baseline {public_baseline:.1%}')
    print(f'Disjoint suite (256 cases): lookup {heldout_lookup:.1%}, baseline {heldout_baseline:.1%}')
    print('Lookup improves by 50 percentage points in public and 0 on disjoint inputs.')
    print('The generating threshold scores 100.0% on both suites.')


if __name__ == '__main__':
    main()
