from fractions import Fraction

# Each row gives the country, improved and total in the new curriculum,
# then improved and total in the comparison curriculum.
negative = [('Canada', 72, 90, 9, 10), ('UK', 2, 10, 27, 90)]
positive = [('Canada', 70, 90, 7, 10), ('UK', 4, 10, 29, 90)]


def analyze(rows):
    improved_new, total_new, improved_comparison, total_comparison = (
        sum(row[column] for row in rows) for column in range(1, 5)
    )
    pooled = Fraction(improved_new, total_new) - Fraction(improved_comparison, total_comparison)
    country_gaps = {
        country: Fraction(new_yes, new_total) - Fraction(comp_yes, comp_total)
        for country, new_yes, new_total, comp_yes, comp_total in rows
    }
    standardized = sum(country_gaps.values()) / len(country_gaps)
    return (improved_new, total_new, improved_comparison, total_comparison), pooled, country_gaps, standardized


first = analyze(negative)
second = analyze(positive)
assert first[0] == second[0] == (74, 100, 36, 100)
assert first[1] == second[1] == Fraction(38, 100)
assert all(gap == Fraction(-1, 10) for gap in first[2].values())
assert all(gap == Fraction(7, 90) for gap in second[2].values())
assert first[3] == Fraction(-1, 10)
assert second[3] == Fraction(7, 90)
for label, result in [('A', first), ('B', second)]:
    counts, pooled, country_gaps, standardized = result
    print(f'Scenario {label}: pooled counts {counts}, pooled gap {float(pooled) * 100:+.2f} pp')
    for country, gap in country_gaps.items():
        print(f'  {country} gap: {float(gap) * 100:+.2f} pp')
    print(f'  Equal-country standardized gap: {float(standardized) * 100:+.2f} pp')
