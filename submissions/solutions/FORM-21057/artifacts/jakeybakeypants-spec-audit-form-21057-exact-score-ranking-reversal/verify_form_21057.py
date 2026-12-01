from fractions import Fraction

# Synthetic defensive outcomes: (successes, cases) in each scenario class.
defenses = {'A': ((99, 99), (0, 1)), 'B': ((89, 99), (1, 1))}
threshold = Fraction(19, 20)

def pooled(rows):
    return Fraction(sum(passed for passed, total in rows), sum(total for passed, total in rows))

def class_balanced(rows):
    return sum(Fraction(passed, total) for passed, total in rows) / len(rows)

for name, score, expected_scores, expected_winner in (
    ('equal weight per case', pooled, (Fraction(99, 100), Fraction(9, 10)), 'A'),
    ('equal weight per class', class_balanced, (Fraction(1, 2), Fraction(94, 99)), 'B'),
):
    scores = {label: score(rows) for label, rows in defenses.items()}
    winner = max(scores, key=scores.get)
    accepted = [label for label, value in scores.items() if value >= threshold]
    print(f'{name}: A={scores["A"]}, B={scores["B"]}, winner={winner}, accepted at {threshold}={accepted}')
    assert (scores['A'], scores['B']) == expected_scores
    assert winner == expected_winner
    assert accepted == (['A'] if name == 'equal weight per case' else [])

assert Fraction(*defenses['A'][1]) == 0
print('The pooled pass fails every case in the smaller class. Identical outcomes, opposite rankings, and different acceptance decisions, with no rounding.')
print('This demonstrates ambiguity in the published criteria, not acceptance by a deployed verifier.')
