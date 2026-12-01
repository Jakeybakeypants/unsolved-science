from fractions import Fraction
from itertools import product

# Stylized notice dispute: (actual receipt, designated channel).
# The affirmative precedent has both facts; the negative has neither.
# Each rule picks the precedent matching its chosen legally relevant fact.
cases = list(product((0, 1), repeat=2))
screen = [case for case in cases if case[0] == case[1]]
crossed = [case for case in cases if case[0] != case[1]]
receipt = tuple(r for r, c in cases)
channel = tuple(c for r, c in cases)


def error(prediction, reference, subset):
    indices = [cases.index(case) for case in subset]
    return Fraction(sum(prediction[i] != reference[i] for i in indices), len(indices))


for case, a, b in zip(cases, receipt, channel):
    split = 'screen' if case in screen else 'crossed'
    print(f'receipt={case[0]} channel={case[1]} {split}: receipt_rule={a} channel_rule={b}')

screen_gap = error(receipt, channel, screen)
crossed_gap = error(receipt, channel, crossed)
full_gap = error(receipt, channel, cases)
# Enumerate all binary decision tables and retain those fitting the screen.
compatible = [rule for rule in product((0, 1), repeat=len(cases)) if error(rule, receipt, screen) == 0]
minimax = min(max(error(rule, truth, cases) for truth in (receipt, channel)) for rule in compatible)
assert screen_gap == 0 and crossed_gap == 1 and full_gap == Fraction(1, 2)
assert len(compatible) == 4 and minimax == Fraction(1, 4)
print(f'Both rules score {1 - screen_gap:.0%} on the same balanced screen')
print(f'Crossed-case disagreement: {crossed_gap:.0%}; full factorial disagreement: {full_gap:.0%}')
print(f'Compatible decision tables: {len(compatible)}; best worst-world full factorial error: {minimax:.0%}')
