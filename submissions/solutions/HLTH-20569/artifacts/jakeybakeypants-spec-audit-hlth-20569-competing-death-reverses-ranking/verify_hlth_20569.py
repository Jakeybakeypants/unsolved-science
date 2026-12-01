from fractions import Fraction


def simulate(death_cutoff, failure_cutoff):
    deaths = failures = intact = 0
    for mortality_rank in range(100):
        for mechanical_rank in range(10):
            if mortality_rank < death_cutoff:
                deaths += 1
            elif mechanical_rank < failure_cutoff:
                failures += 1
            else:
                intact += 1
    total = deaths + failures + intact
    return (Fraction(failures, total), Fraction(deaths, total), Fraction(intact, total))


def show(label, outcomes):
    failure, death, intact = outcomes
    print(f'{label}: failure before death {failure:.1%}, death {death:.1%}, alive with intact implant {intact:.1%}')


baseline = simulate(10, 1)
mortality_only = simulate(70, 1)
candidate = simulate(70, 2)
standardized = simulate(10, 2)
assert baseline[0] == Fraction(9, 100)
assert mortality_only[0] == Fraction(3, 100)
assert candidate[0] == Fraction(6, 100)
assert standardized[0] == Fraction(18, 100)
assert candidate[0] < baseline[0] < standardized[0]
assert candidate[2] < baseline[2]
show('Baseline', baseline)
show('Change mortality only', mortality_only)
show('Candidate with doubled mechanical failure risk', candidate)
show('Same candidate at baseline mortality', standardized)
gain = (baseline[0] - candidate[0]) / baseline[0]
print(f'Apparent relative improvement on failure incidence alone: {gain:.1%}')
print('Mechanical failure risk without early death: baseline 10%; candidate 20%')
