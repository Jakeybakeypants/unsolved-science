from fractions import Fraction


def simulate(demand, served_slots):
    imported = delivered = unserved = losses = 0
    for slot, requested in enumerate(demand):
        served = requested if slot < served_slots else 0
        loss = 100 + served // 10
        delivered += served
        unserved += requested - served
        losses += loss
        imported += served + loss
    assert imported == delivered + losses
    assert delivered + unserved == sum(demand)
    return imported, delivered, unserved


demand = (1000,) * 100
baseline = simulate(demand, 100)
candidate = simulate(demand, 10)
b_import, b_service, b_unserved = baseline
c_import, c_service, c_unserved = candidate
b_intensity = Fraction(b_import, b_service)
c_intensity = Fraction(c_import, c_service)
raw_score_win = c_import < b_import
same_service_win = c_unserved == b_unserved == 0 and raw_score_win
assert raw_score_win and not same_service_win
assert 1 - Fraction(c_import, b_import) == Fraction(33, 40)
assert c_intensity / b_intensity == Fraction(7, 4)
assert Fraction(c_unserved, sum(demand)) == Fraction(9, 10)
print('Each row gives imported, delivered, and unserved energy in Wh.')
print('Baseline:', baseline)
print('Candidate:', candidate)
print('Import-only comparison: candidate wins by 82.5%.')
print(f'Import per delivered Wh: baseline {float(b_intensity):.2f}, candidate {float(c_intensity):.2f} (75% worse).')
print('Equal-service comparison: candidate is ineligible because 90% of demand is unserved.')
print('This tests two interpretations of the published criterion, not a deployed verifier.')
