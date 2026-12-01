from fractions import Fraction

HORIZON = 28

# Each record gives the day of sustained liberation from ventilation.
# None represents death before liberation and before day 28.
baseline = [2] * 40 + [14] * 50 + [None] * 10
candidate = [2] * 40 + [None] * 50 + [None] * 10


def summarize(records):
    survivors = [day for day in records if day is not None]
    mean_duration = Fraction(sum(survivors), len(survivors))
    mortality = Fraction(len(records) - len(survivors), len(records))
    ventilator_free_days = Fraction(
        sum(HORIZON - day for day in survivors), len(records)
    )
    return mean_duration, mortality, ventilator_free_days


base_duration, base_mortality, base_free_days = summarize(baseline)
cand_duration, cand_mortality, cand_free_days = summarize(candidate)
assert len(baseline) == len(candidate) == 100
assert all(after == before or after is None for before, after in zip(baseline, candidate))
additional_deaths = sum(
    before is not None and after is None for before, after in zip(baseline, candidate)
)
assert additional_deaths == 50
assert cand_duration == 2 < base_duration == Fraction(26, 3)
assert cand_mortality == Fraction(3, 5) > base_mortality == Fraction(1, 10)
assert cand_free_days == Fraction(52, 5) < base_free_days == Fraction(87, 5)

print('Synthetic paired cohort of 100 patients')
print(f'Survivor-only ventilation days: {float(base_duration):.2f} -> {float(cand_duration):.2f} (lower scores better)')
print(f'Day-28 mortality: {float(base_mortality):.0%} -> {float(cand_mortality):.0%}')
print(f'Mean day-28 ventilator-free days, with zero for death: {float(base_free_days):.2f} -> {float(cand_free_days):.2f}')
print(f'Additional deaths: {additional_deaths}. All other patient outcomes are identical.')
