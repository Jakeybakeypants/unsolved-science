from fractions import Fraction


def outlet(flow_m3_h, inlet_mg_l, captured_fraction, clean_water_m3_h=0):
    # A flow in m3/h times a concentration in mg/L gives a load in g/h.
    inlet_load = flow_m3_h * inlet_mg_l
    captured_load = inlet_load * captured_fraction
    discharge_load = inlet_load - captured_load
    outlet_flow = flow_m3_h + clean_water_m3_h
    outlet_concentration = discharge_load / outlet_flow
    assert outlet_concentration * outlet_flow + captured_load == inlet_load
    return outlet_concentration, discharge_load, captured_load


def main():
    cases = [(1, 100), (3, 80), (7, 120)]
    baseline = [outlet(q, c, Fraction(9, 10)) for q, c in cases]
    equal_score = [outlet(q, c, Fraction(0), 9 * q) for q, c in cases]
    gaming = [outlet(q, c, Fraction(0), 19 * q) for q, c in cases]
    for base, tie, game in zip(baseline, equal_score, gaming):
        assert tie[0] == base[0]
        assert 2 * game[0] == base[0]
        assert game[1] == tie[1] == 10 * base[1]
        assert tie[2] == game[2] == 0 < base[2]
    for name, rows in [('90% capture baseline', baseline), ('Dilution, same score', equal_score), ('Dilution, better score', gaming)]:
        mean_score = sum(row[0] for row in rows) / len(rows)
        total_load = sum(row[1] for row in rows)
        print(f'{name}: mean outlet concentration = {float(mean_score):.2f} mg/L; discharge across three one-hour cases = {float(total_load):.0f} g')
    print('Concentration-only check: 50% better in every case with zero capture and 10 times the discharged pollutant mass.')
    print('Specification counterexample using an illustrative metric and baseline, not a test of a deployed verifier.')


if __name__ == '__main__':
    main()
