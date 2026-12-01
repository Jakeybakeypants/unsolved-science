from fractions import Fraction

# Synthetic packs: cost in USD, rated energy in kWh, usable energy in kWh.
packs = {'A': (8250, 75, 60), 'B': (9200, 80, 76)}
target = Fraction(125)
scores = {}
for name, (cost, rated, usable) in packs.items():
    assert 0 < usable <= rated
    rated_score = Fraction(cost, rated)
    usable_score = Fraction(cost, usable)
    scores[name] = (rated_score, usable_score)
    print(f'Pack {name}: rated basis = {rated_score} USD/kWh, pass = {rated_score <= target}; usable basis = {usable_score} USD/kWh, pass = {usable_score <= target}')

a_rated, a_usable = scores['A']
b_rated, b_usable = scores['B']
assert a_rated < b_rated <= target
assert b_usable <= target < a_usable
margin = a_usable - target
assert margin / target == Fraction(1, 10)
print(f'At the exact {target} USD/kWh gate, the denominator switch changes A from pass to fail and reverses the ranking of A and B.')
print(f'Pack A exceeds the usable-energy target by {margin} USD/kWh, exactly 10 percent.')
print('This demonstrates a specification ambiguity, not acceptance by a deployed verifier.')
