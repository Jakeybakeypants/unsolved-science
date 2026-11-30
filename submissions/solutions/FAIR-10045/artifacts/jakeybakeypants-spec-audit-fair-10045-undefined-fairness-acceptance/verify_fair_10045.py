from fractions import Fraction

values = ((4, 7, 1), (1, 8, 3), (1, 3, 8))
n = len(values)
k = n - 1

# Each allocation row gives one good's shares across agents.
no_sharing = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
one_sharing = ((1, 0, 0), (Fraction(1, 4), Fraction(3, 4), 0), (0, 0, 1))


def check_allocation(label, allocation):
    assert len(allocation) == len(values[0])
    for shares in allocation:
        assert len(shares) == n
        assert all(0 <= share <= 1 for share in shares)
        assert sum(shares) == 1
    sharings = sum(sum(share > 0 for share in shares) - 1 for shares in allocation)
    assert sharings <= k

    bundle_values = [
        [sum(value * shares[recipient] for value, shares in zip(row, allocation))
         for recipient in range(n)]
        for row in values
    ]
    own_fractions = [Fraction(row[i], sum(values[i])) for i, row in enumerate(bundle_values)]
    max_envy = max(
        Fraction(max(row) - row[i], sum(values[i]))
        for i, row in enumerate(bundle_values)
    )
    proportional = min(own_fractions) >= Fraction(1, n)
    envy_free = max_envy == 0
    print(f'{label}: sharings={sharings}, budget={k}')
    print('  Own values as fractions of total:', ', '.join(map(str, own_fractions)))
    print(f'  Maximum envy as a fraction of total: {max_envy} ({float(max_envy):.0%})')
    print(f'  Proportionality accepts: {proportional}. Envy-freeness accepts: {envy_free}.')
    return sharings, proportional, envy_free, max_envy


assert check_allocation('Zero-sharing allocation', no_sharing) == (0, True, False, Fraction(1, 4))
assert check_allocation('One-sharing allocation', one_sharing) == (1, True, True, Fraction(0))
