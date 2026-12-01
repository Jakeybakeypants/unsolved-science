from fractions import Fraction


def measure(traffic, outage):
    up = tuple(tick not in outage for tick in range(len(traffic)))
    return (
        Fraction(sum(up), len(up)),
        Fraction(sum(load for load, online in zip(traffic, up, strict=True) if online), sum(traffic)),
    )


cutoff = Fraction(199, 200)
outage_a = {0}
outage_b = set(range(990, 1000))
for burst in (10_000, 10**9):
    traffic = (burst,) + (1,) * 999
    a = measure(traffic, outage_a)
    b = measure(traffic, outage_b)
    assert a == (Fraction(999, 1000), Fraction(999, burst + 999))
    assert b == (Fraction(99, 100), Fraction(burst + 989, burst + 999))
    assert a[0] > b[0] and a[1] < b[1]
    print(f'Burst={burst}, total offered transactions={sum(traffic)}, exact cutoff={cutoff}')
    for label, scores, expected in (('A', a, (True, False)), ('B', b, (False, True))):
        passes = tuple(score >= cutoff for score in scores)
        assert passes == expected
        print(f'{label}: uptime={scores[0]} pass={passes[0]}; transaction success={scores[1]} pass={passes[1]}')
    print('Switching the observable reverses both the ranking and the accepted system on the same trace.')
