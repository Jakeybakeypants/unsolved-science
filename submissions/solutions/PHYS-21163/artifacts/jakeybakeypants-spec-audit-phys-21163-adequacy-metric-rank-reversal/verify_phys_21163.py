HOURS = 8760
DEMAND = [100] * 10 + [80] * (HOURS - 10)


def adequacy(firm_mw, outage_prone_mw, outage_hours):
    assert firm_mw + outage_prone_mw == 100
    available = [firm_mw + (0 if h < outage_hours else outage_prone_mw) for h in range(HOURS)]
    shortfall = [max(0, load - supply) for load, supply in zip(DEMAND, available)]
    return sum(s > 0 for s in shortfall), sum(shortfall)


baseline = adequacy(85, 15, 5)
rare_deep = adequacy(0, 100, 1)
frequent_shallow = adequacy(95, 5, 10)
assert baseline == (5, 75)
assert rare_deep == (1, 100)
assert frequent_shallow == (10, 50)
assert rare_deep[0] < baseline[0] < frequent_shallow[0]
assert frequent_shallow[1] < baseline[1] < rare_deep[1]
print('Exact one-scenario annual simulation: identical demand and 100 MW procured in every case')
for name, (lole, eue) in [('baseline', baseline), ('rare deep loss', rare_deep), ('frequent shallow loss', frequent_shallow)]:
    print(f'{name}: LOLE={lole} h/year, EUE={eue} MWh/year')
print('Strict improvement over the baseline on LOLE alone: rare deep loss only')
print('Strict improvement over the baseline on EUE alone: frequent shallow loss only')
