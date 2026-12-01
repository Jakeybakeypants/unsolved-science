from fractions import Fraction


def measure(feed, cake):
    discard = tuple(f - c for f, c in zip(feed, cake))
    assert min(cake + discard) >= 0
    assert sum(cake) + sum(discard) == sum(feed)
    return sum(feed), feed[0], sum(cake), sum(discard)


def metrics(feed, cake):
    return (Fraction(sum(cake), feed[0]),
            Fraction(cake[0], feed[0]),
            Fraction(cake[0], sum(cake)))


def main():
    # Each stream is represented as grams of PHA and grams of other dry solids.
    feed = (60, 40)
    good = (54, 6)
    bad = (24, 36)
    baseline = (42, 8)
    observed = measure(feed, good)
    assert observed == measure(feed, bad)
    measure(feed, baseline)
    total_feed, pha_feed, cake_mass, discard_mass = observed
    low = max(0, cake_mass - (total_feed - pha_feed))
    high = min(cake_mass, pha_feed)
    assert all(measure(feed, (p, cake_mass - p)) == observed
               for p in range(low, high + 1))
    score_good, recovery_good, purity_good = metrics(feed, good)
    score_bad, recovery_bad, purity_bad = metrics(feed, bad)
    score_base, recovery_base, purity_base = metrics(feed, baseline)
    assert score_good == score_bad > score_base
    assert recovery_bad < recovery_base < recovery_good
    assert purity_bad < purity_base < purity_good
    print('Identical observations: feed solids {} g, feed PHA {} g, cake {} g, discard {} g'.format(*observed))
    print(f'True recovery compatible with those measurements: {low / pha_feed:.2%} to {high / pha_feed:.2%}')
    for name, cake in [('Good candidate', good), ('Bad candidate', bad), ('Baseline', baseline)]:
        score, recovery, purity = metrics(feed, cake)
        print(f'{name}: gravimetric proxy {float(score):.2%}; true PHA recovery {float(recovery):.2%}; cake PHA purity {float(purity):.2%}')
    print('Ranking reversal: the bad candidate beats the baseline on the proxy but loses on both PHA recovery and purity.')


if __name__ == '__main__':
    main()
