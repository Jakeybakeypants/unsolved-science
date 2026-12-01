from fractions import Fraction

# Synthetic audit fixture, not observations about the Orlik program.
# Each row is (eligible youths, baseline participants, follow-up participants).
# Eligibility and the participation definition are fixed across both periods.
rows = [(100, 20, 50)] * 9 + [(9100, 4550, 2730)]
assert all(0 <= before <= n and 0 <= after <= n for n, before, after in rows)

catchment_change = sum(Fraction(after - before, n) for n, before, after in rows) / len(rows)
eligible = sum(n for n, _, _ in rows)
baseline = sum(before for _, before, _ in rows)
followup = sum(after for _, _, after in rows)
youth_change = Fraction(followup - baseline, eligible)

assert catchment_change == Fraction(1, 4)
assert youth_change == Fraction(-31, 200)
assert followup - baseline == -1550
assert catchment_change > 0 > youth_change

print(f'Same complete synthetic records: {len(rows)} catchments, {eligible} eligible youths')
print(f'Equal weight per catchment: {float(100 * catchment_change):+.1f} percentage points')
print(f'Equal weight per eligible youth: {float(100 * youth_change):+.1f} percentage points')
print(f'Total participants: {baseline} -> {followup} ({followup - baseline:+d})')
print('A positive-change conclusion reverses when only the aggregation weights change.')
