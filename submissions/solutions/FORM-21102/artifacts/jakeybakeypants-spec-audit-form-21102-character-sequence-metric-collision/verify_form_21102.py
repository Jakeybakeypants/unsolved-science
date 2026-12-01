from collections import Counter
from fractions import Fraction

N = 30
reference = [list(range(N)) for _ in range(N)]
for row in range(1, N):
    a, b = (row + 1) % N, (row + 2) % N
    reference[row][a], reference[row][b] = reference[row][b], reference[row][a]

assert len({tuple(line) for line in reference}) == N
assert all(reference[i][i] == reference[0][i] == i for i in range(N))

clustered = [line.copy() for line in reference]
spread = [line.copy() for line in reference]
for col in range(N):
    wrong = (col + 1) % N
    clustered[0][col] = wrong
    spread[col][col] = wrong


def confusion_by_position(predictions):
    return Counter((col, truth, guess) for expected, predicted in zip(reference, predictions, strict=True) for col, (truth, guess) in enumerate(zip(expected, predicted, strict=True)))


def scores(predictions):
    correct_characters = sum(truth == guess for expected, predicted in zip(reference, predictions, strict=True) for truth, guess in zip(expected, predicted, strict=True))
    correct_sequences = sum(expected == predicted for expected, predicted in zip(reference, predictions, strict=True))
    return Fraction(correct_characters, N * N), Fraction(correct_sequences, N), correct_characters, correct_sequences


assert confusion_by_position(clustered) == confusion_by_position(spread)
print('Position-indexed character confusion counts: exactly identical')
for name, predictions in [('clustered', clustered), ('spread', spread)]:
    char_score, line_score, chars, lines = scores(predictions)
    print(f'{name}: characters {chars}/{N * N} = {char_score}; complete sequences {lines}/{N} = {line_score}')

assert scores(clustered) == (Fraction(29, 30), Fraction(29, 30), 870, 29)
assert scores(spread) == (Fraction(29, 30), Fraction(0), 870, 0)
gap = scores(clustered)[1] - scores(spread)[1]
print(f'Exact complete-sequence accuracy gap: {gap} ({100 * gap} percentage points)')
