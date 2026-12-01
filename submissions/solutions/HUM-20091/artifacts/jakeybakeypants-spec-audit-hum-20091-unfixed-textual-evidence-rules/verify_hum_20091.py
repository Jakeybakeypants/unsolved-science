from fractions import Fraction

# Synthetic annotations for a candidate claim that a motif appears in a majority of passages.
# Both readings use the same passages, annotations, and majority threshold.
passages = ('explicit',) * 20 + ('implicit',) * 60 + ('absent',) * 20
threshold = Fraction(1, 2)

for name, qualifying_labels in (
    ('Explicit mentions only', {'explicit'}),
    ('Explicit mentions and implicit allusions', {'explicit', 'implicit'}),
):
    count = sum(label in qualifying_labels for label in passages)
    rate = Fraction(count, len(passages))
    verdict = 'supported' if rate > threshold else 'rejected'
    print(f'{name}: {count}/{len(passages)} ({float(rate):.0%}), majority claim {verdict}')

explicit = passages.count('explicit')
implicit = passages.count('implicit')
possible_counts = range(explicit, explicit + implicit + 1)
first_passing_count = next(count for count in possible_counts if Fraction(count, len(passages)) > threshold)
print(f'Possible counts if implicit cases can be adjudicated individually: {explicit} through {explicit + implicit}')
print(f'Implicit passages needed to flip the verdict: {first_passing_count - explicit}/{implicit}')
assert explicit < len(passages) * threshold < explicit + implicit
assert first_passing_count - explicit == 31
