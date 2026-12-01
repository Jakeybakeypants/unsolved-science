from math import exp, isclose, log


def exposure(available_dose, ka, ke):
    # Unit distribution volume and first-order absorption and elimination.
    peak_time = log(ka / ke) / (ka - ke)
    peak = available_dose * ka / (ka - ke) * (exp(-ke * peak_time) - exp(-ka * peak_time))
    return available_dose / ke, peak


def score(profile, reference):
    auc_ratio, peak_ratio = (x / y for x, y in zip(profile, reference))
    auc_loss = abs(auc_ratio - 1.0)
    joint_loss = max(auc_loss, abs(peak_ratio - 1.0))
    return auc_ratio, peak_ratio, auc_loss, joint_loss


def main():
    # Same administered dose and elimination; available dose incorporates bioavailability.
    reference = exposure(1.0, 4.0, 1.0)
    baseline = score(exposure(0.9, 4.0, 1.0), reference)
    candidate = score(exposure(1.0, 0.25, 1.0), reference)
    print('Illustrative benchmark completions, not a run of the pending adapter.')
    print('Profile       AUC ratio   Cmax ratio   AUC-only loss   Joint loss')
    for label, values in [('Baseline', baseline), ('Candidate', candidate)]:
        print(f'{label:10s}' + ''.join(f'{value:14.4f}' for value in values))
    assert isclose(candidate[0], 1.0) and isclose(candidate[1], 0.25)
    assert candidate[2] < baseline[2]
    assert candidate[3] > baseline[3]
    print('Lower is better: candidate beats the same baseline on AUC alone and loses when peak error also counts.')


if __name__ == '__main__':
    main()
