from fractions import Fraction


def reported_totals(table):
    school, comparison = table
    return (
        sum(school),
        sum(comparison),
        school[0] + comparison[0],
        school[1] + comparison[1],
    )


def school_prevalence(table):
    school = table[0]
    return Fraction(school[0], sum(school))


def odds_ratio(table):
    (school_asserts, school_other), (comparison_asserts, comparison_other) = table
    return Fraction(school_asserts * comparison_other, school_other * comparison_asserts)


# Rows are Lombrosian and comparison texts. Columns are assertion and other.
# Fix the corpus size and all four margins. Enumerate compatible linkages.
tables = [((count, 10 - count), (10 - count, count)) for count in range(11)]
assert all(reported_totals(table) == (10, 10, 10, 10) for table in tables)
prevalences = [school_prevalence(table) for table in tables]
assert min(prevalences) == 0 and max(prevalences) == 1

low, high = tables[1], tables[9]
assert odds_ratio(low) == Fraction(1, 81)
assert odds_ratio(high) == 81
print('Synthetic corpus with identical published margins in every case')
print('School, comparison, assertion, other totals:', reported_totals(low))
print('Compatible joint tables:', len(tables))
print('Identified range for school assertion prevalence:', min(prevalences), 'to', max(prevalences))
print('Interior case A:', low, '| school prevalence:', school_prevalence(low), '| odds ratio:', odds_ratio(low))
print('Interior case B:', high, '| school prevalence:', school_prevalence(high), '| odds ratio:', odds_ratio(high))
