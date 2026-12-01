from fractions import Fraction


def mean_gain(candidate, baseline, task_ids):
    return Fraction(sum(candidate[i] - baseline[i] for i in task_ids), len(task_ids))


def main():
    task_ids = range(100)
    local_ids = range(10)
    held_out_ids = range(10, 100)
    baseline = (1,) * 100
    candidates = ((2,) * 100, (2,) * 10 + (0,) * 90)
    local_transcripts = [tuple((i, baseline[i], candidate[i]) for i in local_ids) for candidate in candidates]
    local_gains = [mean_gain(candidate, baseline, local_ids) for candidate in candidates]
    held_out_gains = [mean_gain(candidate, baseline, held_out_ids) for candidate in candidates]
    target_gains = [mean_gain(candidate, baseline, task_ids) for candidate in candidates]
    assert local_transcripts[0] == local_transcripts[1]
    assert local_gains == [Fraction(1), Fraction(1)]
    assert held_out_gains == [Fraction(1), Fraction(-1)]
    assert target_gains == [Fraction(1), Fraction(-4, 5)]
    print('Identical local transcripts across all 10 checked tasks')
    for index, (local, held_out, target) in enumerate(zip(local_gains, held_out_gains, target_gains), start=1):
        print(f'Candidate {index}: exact local gain {local}, held-out gain {held_out}, full-frame gain {target}')
    print(f'Full-frame gain gap: {target_gains[0] - target_gains[1]} score units')


if __name__ == '__main__':
    main()
