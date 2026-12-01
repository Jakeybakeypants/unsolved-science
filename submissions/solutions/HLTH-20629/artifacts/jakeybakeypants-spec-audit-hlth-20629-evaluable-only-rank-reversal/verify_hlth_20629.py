from fractions import Fraction as F

# Each row is a pretreatment stratum: enrolled, assessed, assessed resistant.
visible = ((500, 450, 45), (500, 450, 135))
# The same 100 missing labels have two possible completions.
worlds = {'low': (5, 5), 'high': (45, 45)}

def completed(hidden_positives):
    rows = []
    for (n, m, y), k in zip(visible, hidden_positives):
        assert 0 <= k <= n - m
        rows.append((n, m, y, k))
    return tuple(rows)

def brier(p, counts):
    return sum(y * (1 - q)**2 + (n - y) * q**2
               for q, (n, y) in zip(p, counts)) / sum(n for n, _ in counts)

def show(label, scores):
    print(label + ': ' + ', '.join(f'{name}={float(score):.4f}'
                                  for name, score in scores.items()))

low, high = (completed(k) for k in worlds.values())
assert tuple(row[:3] for row in low) == tuple(row[:3] for row in high) == visible
assessed = tuple((m, y) for _, m, y in visible)
prevalence = F(sum(y for _, y in assessed), sum(m for m, _ in assessed))
forecasts = {'baseline': (prevalence, prevalence),
             'A': (F(10, 100), F(28, 100)),
             'B': (F(18, 100), F(36, 100))}
observed_scores = {name: brier(p, assessed) for name, p in forecasts.items()}
assert observed_scores['A'] < observed_scores['B'] < observed_scores['baseline']
show('Assessed-only Brier in both worlds', observed_scores)
for label, world in (('low', low), ('high', high)):
    full = tuple((n, y + k) for n, _, y, k in world)
    scores = {name: brier(p, full) for name, p in forecasts.items()}
    best, other = ('A', 'B') if label == 'low' else ('B', 'A')
    assert scores[other] - scores[best] == F(64, 10000)
    show('All-enrolled Brier, ' + label + ' world', scores)
    print(f'Winner: {best}; pairwise Brier advantage: {float(scores[other] - scores[best]):.4f}')
