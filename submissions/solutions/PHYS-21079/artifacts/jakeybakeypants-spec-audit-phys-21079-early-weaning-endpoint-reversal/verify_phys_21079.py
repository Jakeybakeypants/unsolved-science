from math import sqrt

# Each row lists day-30 counts: durable success, alive without success, dead.
# First row: initially decannulated by 48 hours. Second row: not decannulated by then.
control = ((500, 50, 50), (100, 200, 100))
worlds = {
    'durable harm': ((400, 200, 200), (50, 50, 100)),
    'durable benefit': ((680, 70, 50), (70, 80, 50)),
}


def endpoints(table):
    assert all(count >= 0 for row in table for count in row)
    n = sum(sum(row) for row in table)
    early = sum(table[0])
    durable = sum(row[0] for row in table)
    return n, early, durable


def contrast(treated, control_count, n):
    p, q = treated / n, control_count / n
    rd = p - q
    margin = 1.96 * sqrt((p * (1 - p) + q * (1 - q)) / n)
    return rd, rd - margin, rd + margin


n, c_early, c_durable = endpoints(control)
observed = {}
for name, table in worlds.items():
    nt, t_early, t_durable = endpoints(table)
    assert nt == n == 1000
    early = contrast(t_early, c_early, n)
    durable = contrast(t_durable, c_durable, n)
    observed[name] = ((t_early, c_early), early, durable)
    print(f'{name}: early counts {t_early}/{n} vs {c_early}/{n}; '
          f'durable counts {t_durable}/{n} vs {c_durable}/{n}')
    for label, (rd, lo, hi) in [('48-hour decannulation', early), ('30-day durable success', durable)]:
        print(f'  {label}: RD {100 * rd:+.1f} pp; nominal 95% CI [{100 * lo:+.1f}, {100 * hi:+.1f}] pp')

harm, benefit = observed['durable harm'], observed['durable benefit']
assert harm[0] == benefit[0] and harm[1] == benefit[1]
assert harm[1][1] > 0 and harm[2][2] < 0 and benefit[2][1] > 0
print('PROOF: The identical positive early result is compatible with opposite durable conclusions, even with complete follow-up.')
