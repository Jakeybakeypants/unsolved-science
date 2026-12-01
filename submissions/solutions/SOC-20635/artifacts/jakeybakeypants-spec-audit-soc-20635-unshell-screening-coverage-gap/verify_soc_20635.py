from fractions import Fraction

# Illustrative Article 6 gateway profiles, repeated in both lookback years.
# Columns: relevant income percent, cross-border share of relevant income
# percent, outsourced administration and significant decision-making.
# Assume no applicable gateway exclusion; this is not a legal classifier.
profiles = ((80, 70, True),) * 100 + ((70, 70, True),) * 900
flags = tuple(r > 75 and c >= 60 and outsourced for r, c, outsourced in profiles)

# Independent reference labels for the policy target, not legal gateway status.
# Both scenarios have the same adjudicated outcomes for all flagged firms.
reviewed = (True,) * 90 + (False,) * 10
world_a = reviewed + (False,) * 900
world_b = reviewed + (True,) * 810 + (False,) * 90

def review_record(labels):
    return tuple((profile, flag, label if flag else None)
                 for profile, flag, label in zip(profiles, flags, labels))

def recall(labels):
    hits = sum(flag and label for flag, label in zip(flags, labels))
    return Fraction(hits, sum(labels))

assert review_record(world_a) == review_record(world_b)
flagged = sum(flags)
true_positives = sum(reviewed)
unreviewed = len(flags) - flagged
precision = Fraction(true_positives, flagged)
low = Fraction(true_positives, true_positives + unreviewed)
high = Fraction(1)
assert precision == Fraction(9, 10)
assert recall(world_a) == 1 and recall(world_b) == Fraction(1, 10)
assert recall(reviewed + (True,) * unreviewed) == low
print(f'Identical review records: {len(flags)} profiles, {flagged} flags, {true_positives} confirmed positives')
print(f'Reviewed precision in both scenarios: {float(precision):.1%}')
print(f'Population recall: {float(recall(world_a)):.1%} versus {float(recall(world_b)):.1%}')
print(f'Sharp recall bounds from the review record: {low} to {high} ({float(low):.2%} to {float(high):.2%})')
