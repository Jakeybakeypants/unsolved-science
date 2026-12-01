from collections import Counter, defaultdict
from fractions import Fraction

# English sale of goods, with no applicable exception other than section 23.
# Each row gives the seller's title history, whether the buyer purchases
# in good faith without notice of the defect, and the expected title result.
# Theft controls follow section 21. The voidable-title pairs follow section 23.
CASES = (
    ('stolen', True, False),
    ('stolen', False, False),
    ('voidable_unavoided_at_sale', True, True),
    ('voidable_unavoided_at_sale', False, False),
    ('voidable_avoided_before_sale', True, False),
    ('voidable_avoided_before_sale', False, False),
)


def projected_facts(history, qualified_buyer):
    return history != 'stolen', qualified_buyer


def timing_blind_rule(history, qualified_buyer):
    originated_with_voidable_title, buyer_qualified = projected_facts(history, qualified_buyer)
    return originated_with_voidable_title and buyer_qualified


def correct_count(rows):
    return sum(timing_blind_rule(history, qualified) == expected
               for history, qualified, expected in rows)


screen = tuple(row for row in CASES if row[0] != 'voidable_avoided_before_sale')
matched_pair = tuple(row for row in CASES if row[0] != 'stolen' and row[1])
groups = defaultdict(Counter)
for history, qualified, expected in matched_pair:
    groups[projected_facts(history, qualified)][expected] += 1
best_timing_blind = sum(max(counts.values()) for counts in groups.values())

assert correct_count(screen) == 4
assert correct_count(CASES) == 5
assert len(matched_pair) == 2 and len(groups) == 1 and best_timing_blind == 1
assert timing_blind_rule('voidable_avoided_before_sale', True)

print(f'Illustrative reproducible screen: {correct_count(screen)}/{len(screen)} correct')
print(f'Expanded suite: {correct_count(CASES)}/{len(CASES)} correct')
for history, qualified, expected in matched_pair:
    observed = projected_facts(history, qualified)
    predicted = timing_blind_rule(history, qualified)
    print(f'{history}: projected facts={observed}, expected good title={expected}, predicted={predicted}')
print(f'Maximum accuracy on the matched pair without avoidance timing: {Fraction(best_timing_blind, len(matched_pair))}')