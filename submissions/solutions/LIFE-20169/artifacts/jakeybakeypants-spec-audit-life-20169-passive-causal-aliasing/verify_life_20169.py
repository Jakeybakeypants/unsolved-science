from fractions import Fraction
from itertools import product


def table(direct, intervention=None):
    counts = [[0, 0], [0, 0]]
    for u, i, j in product(range(2), range(20), range(20)):
        e1, e2 = int(i == 0), int(j == 0)
        natural_a = u if direct else u ^ e1
        a = natural_a if intervention is None else intervention
        b = (a ^ e1 ^ e2) if direct else (u ^ e2)
        counts[a][b] += 1
    return counts


def risk(direct, a):
    counts = table(direct, a)
    return Fraction(counts[a][1], sum(counts[a]))


passive = table(True)
assert passive == table(False) == [[362, 38], [38, 362]]
total = sum(map(sum, passive))
accuracy = Fraction(passive[0][0] + passive[1][1], total)
assert accuracy == Fraction(181, 200)
print('Shared passive joint probabilities (rows A, columns B):')
for row in passive:
    print(' '.join(str(Fraction(n, total)) for n in row))
print(f'Both models: passive accuracy of predicting B=A is {accuracy:.1%}')
print('Passive likelihood ratio is exactly 1 for any sequence of independent trials.')
for direct, name, expected in [(True, 'Direct influence', Fraction(81, 100)), (False, 'Common input only', Fraction(0))]:
    p0, p1 = risk(direct, 0), risk(direct, 1)
    effect = p1 - p0
    assert effect == expected
    print(f'{name}: P(B=1 | do(A=0))={p0}, P(B=1 | do(A=1))={p1}, risk difference={effect}')
