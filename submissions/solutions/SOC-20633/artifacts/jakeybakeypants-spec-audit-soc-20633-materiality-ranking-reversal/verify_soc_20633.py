from fractions import Fraction


def main():
    # Synthetic reference rubric: all ten issues are material, but their impacts differ.
    impact = {'major': 91} | {f'minor_{i}': 1 for i in range(1, 10)}
    # Each row associates a fully covered reference issue with its disclosure word count.
    reports = {
        'A': {'major': 90},
        'B': {issue: 10 for issue in impact if issue != 'major'},
    }
    total_impact = sum(impact.values())
    cutoff = Fraction(4, 5)
    counts = {}
    weighted = {}
    for name, disclosures in reports.items():
        words = sum(disclosures.values())
        assert words == 90
        counts[name] = Fraction(len(disclosures), len(impact))
        weighted[name] = Fraction(sum(impact[issue] for issue in disclosures), total_impact)
        print(f'{name}: words={words}; issue-count recall={counts[name]:.0%}; impact-weighted recall={weighted[name]:.0%}')
    count_pass = [name for name, score in counts.items() if score >= cutoff]
    weighted_pass = [name for name, score in weighted.items() if score >= cutoff]
    assert counts['B'] > counts['A'] and weighted['A'] > weighted['B']
    assert count_pass == ['B'] and weighted_pass == ['A']
    print(f'At the same illustrative {cutoff:.0%} floor, issue-count recall accepts {count_pass[0]} only; impact-weighted recall accepts {weighted_pass[0]} only.')
    print('The count-based winner omits 91% of the reference impact at the same word budget.')


if __name__ == '__main__':
    main()
