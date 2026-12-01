from fractions import Fraction

N = 50
retained = 25
cutoff = Fraction(4, 5)
first_round = (1,) * 22 + (0,) * 3 + (1,) * 8 + (0,) * 17
observed_final = first_round[:retained] + (None,) * (N - retained)


def observe(final):
    return first_round, final[:retained] + (None,) * (N - retained)


observations = (first_round, observed_final)
responded = tuple(v for v in observed_final if v is not None)
reported = Fraction(sum(responded), len(responded))
missing = N - len(responded)
possible = set()
for yes in range(missing + 1):
    full_final = responded + (1,) * yes + (0,) * (missing - yes)
    assert observe(full_final) == observations
    possible.add(Fraction(sum(full_final), N))

no_change_panel = Fraction(sum(first_round), N)
assert observe(first_round) == observations
assert reported >= cutoff > no_change_panel
assert min(possible) == Fraction(22, 50)
assert max(possible) == Fraction(47, 50)
assert min(possible) < cutoff <= max(possible)
print(f'Illustrative consensus cutoff: {cutoff:.0%}')
print(f'Final respondents: {sum(responded)}/{len(responded)} endorse = {reported:.0%} (passes)')
print(f'Full original panel if nobody changed their view: {no_change_panel:.0%} (fails)')
print(f'Sharp original-panel bounds from identical observed records: {min(possible):.0%} to {max(possible):.0%}')
print('The same observed records permit both passing and failing original-panel consensus.')
