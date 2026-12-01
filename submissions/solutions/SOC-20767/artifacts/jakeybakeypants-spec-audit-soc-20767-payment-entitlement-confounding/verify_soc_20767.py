from fractions import Fraction


def observed_distribution(model):
    distribution = {}
    for cohort, (entitlement, fulfillment) in model.items():
        paid = entitlement * fulfillment
        distribution[cohort, True] = paid / 2
        distribution[cohort, False] = (1 - paid) / 2
    return distribution


def overall_entitlement(model):
    return sum(entitlement for entitlement, _ in model.values()) / len(model)


def main():
    # Synthetic cohorts have equal population shares.
    # Payments occur only when the worker is entitled.
    narrow = {
        'routine': (Fraction(4, 5), Fraction(1)),
        'disputed': (Fraction(1, 5), Fraction(1)),
    }
    broad = {
        'routine': (Fraction(4, 5), Fraction(1)),
        'disputed': (Fraction(4, 5), Fraction(1, 4)),
    }
    narrow_observed = observed_distribution(narrow)
    broad_observed = observed_distribution(broad)
    distance = sum(abs(narrow_observed[k] - broad_observed[k]) for k in narrow_observed) / 2
    overall_gap = overall_entitlement(broad) - overall_entitlement(narrow)
    disputed_gap = broad['disputed'][0] - narrow['disputed'][0]
    assert sum(narrow_observed.values()) == sum(broad_observed.values()) == 1
    assert distance == 0
    assert overall_gap == Fraction(3, 10)
    assert disputed_gap == Fraction(3, 5)
    print('Cohort-by-payment distribution under both models:', narrow_observed)
    print('Total variation distance:', distance)
    print('Overall legal entitlement:', overall_entitlement(narrow), 'vs', overall_entitlement(broad))
    print('Overall entitlement gap:', 100 * overall_gap, 'percentage points')
    print('Disputed-cohort entitlement gap:', 100 * disputed_gap, 'percentage points')


if __name__ == '__main__':
    main()
