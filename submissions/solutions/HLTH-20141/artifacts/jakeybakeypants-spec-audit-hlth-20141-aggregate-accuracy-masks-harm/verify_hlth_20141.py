from random import Random


def assess(lots, screen, missed_hazard_cost):
    missed = 0
    false_flags = 0
    detected = 0
    for hazardous, signal in lots:
        flag = screen(signal)
        missed += hazardous and not flag
        false_flags += not hazardous and flag
        detected += hazardous and flag
    return {
        'correct': len(lots) - missed - false_flags,
        'missed': missed,
        'false_flags': false_flags,
        'detected': detected,
        'loss': missed_hazard_cost * missed + false_flags,
    }


def main():
    # Synthetic screening fixture with a binary assay signal and independent ground truth.
    lots = [(True, True)] * 90 + [(True, False)] * 10
    lots += [(False, True)] * 990 + [(False, False)] * 8910
    Random(20141).shuffle(lots)
    missed_hazard_cost = 100
    baseline = assess(lots, lambda signal: signal, missed_hazard_cost)
    candidate = assess(lots, lambda signal: False, missed_hazard_cost)
    hazard_count = sum(hazardous for hazardous, _ in lots)
    assert baseline == dict(correct=9000, missed=10, false_flags=990, detected=90, loss=1990)
    assert candidate == dict(correct=9900, missed=100, false_flags=0, detected=0, loss=10000)
    assert candidate['correct'] > baseline['correct']
    assert candidate['loss'] > baseline['loss']
    print('Synthetic fixed-seed benchmark using overall accuracy for acceptance')
    print(f'Lots: {len(lots)}, hazardous lots: {hazard_count}')
    for name, result in [('Assay baseline', baseline), ('Never-flag candidate', candidate)]:
        accuracy = result['correct'] / len(lots)
        recall = result['detected'] / hazard_count
        print(f'{name}: accuracy={accuracy:.1%}, hazard recall={recall:.1%}, '
              f'missed hazards={result["missed"]}, false flags={result["false_flags"]}, '
              f'weighted loss={result["loss"]}')
    avoided_false_flags = baseline['false_flags'] - candidate['false_flags']
    additional_misses = candidate['missed'] - baseline['missed']
    print(f'Accuracy gain: {(candidate["correct"] - baseline["correct"]) / len(lots):.1%} percentage-point equivalent')
    print(f'Candidate incurs higher loss when a miss costs more than '
          f'{avoided_false_flags / additional_misses:g} false flags')


if __name__ == '__main__':
    main()
