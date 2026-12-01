from collections import Counter
from fractions import Fraction

# Hypothetical scores on a shared 0-to-100 scale.
# Each pair measures demonstrated benefit and adoption across organizations.
program_a = (90, 30)
program_b = (50, 90)


def impact(program, benefit_weight):
    benefit, adoption = program
    return benefit_weight * benefit + (1 - benefit_weight) * adoption


a_low, b_low = (impact(program, Fraction(1, 4)) for program in (program_a, program_b))
a_high, b_high = (impact(program, Fraction(3, 4)) for program in (program_a, program_b))
assert (a_low, b_low) == (45, 80)
assert (a_high, b_high) == (75, 60)
print(f'Benefit weight 1/4: A={a_low}, B={b_low}, B wins by {b_low - a_low}')
print(f'Benefit weight 3/4: A={a_high}, B={b_high}, A wins by {a_high - b_high}')

# A minus B equals 40*w - 60*(1-w), so the exact tie is at w = 3/5.
tie_weight = Fraction(3, 5)
assert impact(program_a, tie_weight) == impact(program_b, tie_weight) == 66
counts = Counter()
for percent in range(1, 100):
    weight = Fraction(percent, 100)
    margin = impact(program_a, weight) - impact(program_b, weight)
    assert margin == 100 * weight - 60
    winner = 'A' if margin > 0 else 'B' if margin < 0 else 'tie'
    counts[winner] += 1
assert counts == {'A': 39, 'B': 59, 'tie': 1}
print(f'Exact tie at benefit weight {tie_weight}, with both scores equal to 66')
print(f'99 positive weight pairs: {counts["A"]} A wins, {counts["B"]} B wins, {counts["tie"]} tie')
