from fractions import Fraction


def score_allocation(allocation, demand, benefit_per_kit, budget):
    assert len(allocation) == len(demand) == len(benefit_per_kit)
    assert sum(allocation) == budget
    assert all(0 <= kits <= need for kits, need in zip(allocation, demand))
    total_benefit = sum(kits * benefit for kits, benefit in zip(allocation, benefit_per_kit))
    minimum_coverage = min(Fraction(kits, need) for kits, need in zip(allocation, demand))
    return total_benefit, minimum_coverage


def main():
    demand = (100, 100)
    benefit_per_kit = (2, 1)
    budget = 100
    baseline = (50, 50)
    candidate = (90, 10)
    baseline_benefit, baseline_coverage = score_allocation(baseline, demand, benefit_per_kit, budget)
    candidate_benefit, candidate_coverage = score_allocation(candidate, demand, benefit_per_kit, budget)
    benefit_gain = Fraction(candidate_benefit - baseline_benefit, baseline_benefit)
    coverage_change = candidate_coverage - baseline_coverage
    assert benefit_gain == Fraction(4, 15)
    assert coverage_change == Fraction(-2, 5)
    print(f'Budget: {budget} kits. Demand: {demand}. Baseline: {baseline}. Candidate: {candidate}.')
    print(f'Total benefit: {baseline_benefit} -> {candidate_benefit} (+{float(benefit_gain):.2%}). Candidate beats baseline.')
    print(f'Minimum group coverage: {float(baseline_coverage):.0%} -> {float(candidate_coverage):.0%} ({float(100 * coverage_change):+.0f} percentage points). Candidate loses to baseline.')


if __name__ == '__main__':
    main()
