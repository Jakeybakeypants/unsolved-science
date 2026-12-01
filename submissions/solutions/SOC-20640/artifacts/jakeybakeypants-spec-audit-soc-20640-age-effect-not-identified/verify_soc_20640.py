from fractions import Fraction as F

# Synthetic binary task scores, not data from the source paper.
means = {'child': (F(9, 20), F(1, 2)), 'adult': (F(11, 20), F(3, 5))}
gaps = (F(2, 5), F(1, 5))
patterns = ((0, 0), (0, 1), (1, 0), (1, 1))

def score_table(group, p_high):
    low = tuple(mean - p_high * gap for mean, gap in zip(means[group], gaps))
    high = tuple(base + gap for base, gap in zip(low, gaps))
    assert all(0 < a < b < 1 for a, b in zip(low, high))
    table = []
    for x, y in patterns:
        prob = F(0)
        for weight, (a, b) in ((1 - p_high, low), (p_high, high)):
            prob += weight * (a if x else 1 - a) * (b if y else 1 - b)
        table.append(prob)
    assert sum(table) == 1
    return tuple(table)

worlds = {
    'A': {'child': F(1, 4), 'adult': F(3, 4)},
    'B': {'child': F(3, 4), 'adult': F(1, 4)},
}
expected = {'child': (58, 52, 42, 48), 'adult': (39, 51, 41, 69)}
for group in ('child', 'adult'):
    a = score_table(group, worlds['A'][group])
    b = score_table(group, worlds['B'][group])
    assert a == b == tuple(F(count, 200) for count in expected[group])
    print(f'{group}: identical exact probabilities for 00, 01, 10, 11: {expected[group]} / 200')

effects = [world['adult'] - world['child'] for world in worlds.values()]
assert effects == [F(1, 2), F(-1, 2)]
print(f'Adult minus child latent high-state prevalence: A={effects[0]}, B={effects[1]}')
print('The full observable distributions agree exactly, but the latent age contrast reverses.')
