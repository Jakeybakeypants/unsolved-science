from fractions import Fraction


def reduction(control, treated):
    return Fraction(sum(control) - sum(treated), sum(control))


def main():
    # Each tuple contains outcomes for four matched virtual tumors.
    arms = ('control', 'baseline_target', 'candidate_target')
    marker = dict(zip(arms, [(90, 100, 100, 110), (72, 80, 80, 88), (9, 10, 10, 11)]))
    marker_scores = {arm: reduction(marker['control'], marker[arm]) for arm in arms[1:]}
    assert marker_scores['candidate_target'] - marker_scores['baseline_target'] == Fraction(7, 10)

    # Both worlds expose the same marker data and the same baseline outcomes.
    burden = {
        'control': (90, 100, 100, 110),
        'baseline_target': (54, 60, 60, 66),
    }
    worlds = {
        'candidate_benefits': (36, 40, 40, 44),
        'candidate_harms': (108, 120, 120, 132),
    }
    baseline_effect = reduction(burden['control'], burden['baseline_target'])
    print('Baseline marker reduction:', format(float(marker_scores['baseline_target']), '.0%'))
    print('Candidate marker reduction in both worlds:', format(float(marker_scores['candidate_target']), '.0%'))
    print('Candidate marker-score margin: +70 percentage points')
    print('Baseline tumor-burden reduction in both worlds:', format(float(baseline_effect), '.0%'))
    margins = {}
    for world, candidate_burden in worlds.items():
        effect = reduction(burden['control'], candidate_burden)
        margins[world] = effect - baseline_effect
        print(f'{world}: candidate tumor-burden reduction {float(effect):+.0%}, margin vs baseline {float(margins[world] * 100):+.0f} percentage points')
    assert margins == {'candidate_benefits': Fraction(1, 5), 'candidate_harms': Fraction(-3, 5)}
    print('The identical marker score gives the same benchmark win in both worlds while the treatment ranking reverses.')


if __name__ == '__main__':
    main()
