from fractions import Fraction

# Synthetic detection counts after matching, not challenge data.
# Each pair is (matched positives, ground-truth positives) for one sequence.
submissions = {
    'A': ((99, 99), (0, 1)),
    'B': ((90, 99), (1, 1)),
    'C': ((98, 99), (1, 1)),
}
cutoff = Fraction(19, 20)

def scores(rows):
    pooled = Fraction(sum(tp for tp, n in rows), sum(n for tp, n in rows))
    per_sequence = [Fraction(tp, n) for tp, n in rows]
    return pooled, sum(per_sequence) / len(per_sequence)

results = {name: scores(rows) for name, rows in submissions.items()}
assert results == {
    'A': (Fraction(99, 100), Fraction(1, 2)),
    'B': (Fraction(91, 100), Fraction(21, 22)),
    'C': (Fraction(99, 100), Fraction(197, 198)),
}

a_pool, a_macro = results['A']
b_pool, b_macro = results['B']
c_pool, c_macro = results['C']
assert a_pool >= cutoff > b_pool
assert b_macro >= cutoff > a_macro
assert a_pool == c_pool and c_macro - a_macro == Fraction(49, 99)

print(f'Illustrative exact cutoff: {cutoff}')
for name, (pooled, macro) in results.items():
    print(f'{name}: pooled recall={pooled}, pass={pooled >= cutoff}; equal-sequence recall={macro}, pass={macro >= cutoff}')
print('A and B swap rank and pass status when only the aggregation changes.')
print(f'A and C tie on pooled recall but differ by {c_macro - a_macro} on equal-sequence recall.')
