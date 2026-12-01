from collections import defaultdict
from fractions import Fraction


def main():
    # Synthetic census for one period: one row per completed principal appointment.
    # A True flag means the final appointment was made through open competition.
    counts = [(1000, 900)] + [(10, 1)] * 11
    rows = [(country, i, i < competitive)
            for country, (total, competitive) in enumerate(counts, 1)
            for i in range(total)]
    assert len({(country, i) for country, i, flag in rows}) == len(rows)

    by_country = defaultdict(list)
    for country, i, flag in rows:
        by_country[country].append(flag)
    rates = {country: Fraction(sum(flags), len(flags))
             for country, flags in by_country.items()}
    per_appointment = Fraction(sum(flag for country, i, flag in rows), len(rows))
    per_country = sum(rates.values(), Fraction(0)) / len(rates)
    gap = per_appointment - per_country

    assert len(by_country) == 12 and len(rows) == 1110
    assert per_appointment == Fraction(911, 1110)
    assert per_country == Fraction(1, 6)
    assert per_country < Fraction(1, 2) < per_appointment
    print(f'Same complete input: {len(rows)} appointments across {len(by_country)} synthetic countries')
    print(f'Uniform over appointments: {per_appointment} = {per_appointment:.2%}; above 50%')
    print(f'Uniform over countries, then appointments: {per_country} = {per_country:.2%}; below 50%')
    print(f'Denominator switch changes the rate by {float(gap) * 100:.2f} percentage points')


if __name__ == '__main__':
    main()
