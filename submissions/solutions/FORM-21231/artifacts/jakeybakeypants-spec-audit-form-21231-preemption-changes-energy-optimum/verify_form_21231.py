from fractions import Fraction as Q

JOBS = {'A': (0, 3, 2), 'B': (1, 2, 1)}


def verify(schedule, allow_preemption):
    work = dict.fromkeys(JOBS, Q(0))
    segments = dict.fromkeys(JOBS, 0)
    energy = Q(0)
    previous_end = Q(0)
    for job, start, end, speed in schedule:
        release, deadline, required_work = JOBS[job]
        assert release <= start < end <= deadline
        assert previous_end <= start and speed > 0
        duration = end - start
        work[job] += duration * speed
        energy += duration * speed ** 2
        segments[job] += 1
        previous_end = end
    assert all(work[job] == data[2] for job, data in JOBS.items())
    if not allow_preemption and any(count > 1 for count in segments.values()):
        return None
    return energy


def main():
    preemptive = [('A', Q(0), Q(1), Q(1)), ('B', Q(1), Q(2), Q(1)), ('A', Q(2), Q(3), Q(1))]
    nonpreemptive = [('A', Q(0), Q(4, 3), Q(3, 2)), ('B', Q(4, 3), Q(2), Q(3, 2))]
    total_work = sum(data[2] for data in JOBS.values())
    release_a, deadline_a, _ = JOBS['A']
    release_b, deadline_b, _ = JOBS['B']
    # Cauchy-Schwarz gives energy >= total_work squared / active span.
    preemptive_bound = Q(total_work ** 2, deadline_a - release_a)
    # A before B puts all work in [release_a, deadline_b].
    # B before A puts all work in [release_b, deadline_a].
    nonpreemptive_span = max(deadline_b - release_a, deadline_a - release_b)
    nonpreemptive_bound = Q(total_work ** 2, nonpreemptive_span)
    assert verify(preemptive, True) == preemptive_bound == Q(3)
    assert verify(nonpreemptive, False) == nonpreemptive_bound == Q(9, 2)
    assert verify(preemptive, False) is None
    target = Q(3)
    assert preemptive_bound <= target < nonpreemptive_bound
    gap_percent = 100 * (nonpreemptive_bound - preemptive_bound) / preemptive_bound
    print(f'Exact preemptive optimum: {preemptive_bound}')
    print(f'Exact nonpreemptive optimum: {nonpreemptive_bound} ({gap_percent}% higher)')
    print(f'Energy target {target}: feasible with preemption and impossible without it')


if __name__ == '__main__':
    main()
