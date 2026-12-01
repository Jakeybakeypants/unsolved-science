SOIL_UG = 100
SUBSTRATE_UG = 10000
MIN_SOIL_REMOVAL_UG = 95
MAX_SUBSTRATE_LOSS_UG = 1


def response(dose_index, selective):
    soil_loss, substrate_loss = ((10 * dose_index, 0) if selective
                                 else (dose_index, 9 * dose_index))
    assert 0 <= soil_loss <= SOIL_UG
    assert 0 <= substrate_loss <= SUBSTRATE_UG
    return soil_loss, substrate_loss


def final_mass(losses):
    return SOIL_UG + SUBSTRATE_UG - sum(losses)


def selective_cleaning_pass(losses):
    soil_loss, substrate_loss = losses
    return (soil_loss >= MIN_SOIL_REMOVAL_UG
            and substrate_loss <= MAX_SUBSTRATE_LOSS_UG)


good = [response(d, True) for d in range(11)]
bad = [response(d, False) for d in range(11)]
max_gap = max(abs(final_mass(a) - final_mass(b)) for a, b in zip(good, bad))
assert max_gap == 0
print(f'Maximum final-mass difference across 11 doses: {max_gap} ug')
for label, losses in [('Selective cleaning', good[-1]), ('Erosive response', bad[-1])]:
    soil_loss, substrate_loss = losses
    apparent = 100 * sum(losses) / SOIL_UG
    actual = 100 * soil_loss / SOIL_UG
    print(f'{label}: apparent removal {apparent:.0f}%, true removal {actual:.0f}%, substrate loss {substrate_loss} ug, passes illustrative limits: {selective_cleaning_pass(losses)}')
assert selective_cleaning_pass(good[-1]) and not selective_cleaning_pass(bad[-1])
measured_loss = SOIL_UG + SUBSTRATE_UG - final_mass(good[-1])
low = max(0, measured_loss - SUBSTRATE_UG)
high = min(SOIL_UG, measured_loss)
assert (low, high) == (0, 100)
print(f'At the last dose, gravimetry alone permits {low} to {high} ug of true soil removal by mass balance.')
