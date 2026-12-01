from itertools import permutations


def completion_times(schedule, durations):
    completed = [0] * len(durations[0])
    for worker, tasks in enumerate(schedule):
        elapsed = 0
        for task in tasks:
            elapsed += durations[worker][task]
            completed[task] = elapsed
    return tuple(completed)


def main():
    # Rows are workers and columns are tasks. Both tasks are released at time zero.
    durations = ((1, 3), (3, 9))
    # Each permutation and cut yields two ordered worker queues.
    schedules = [
        (order[:cut], order[cut:])
        for order in permutations(range(2))
        for cut in range(3)
    ]
    # For either objective, removing idle time never worsens a fixed queue order.
    metrics = {}
    for schedule in schedules:
        times = completion_times(schedule, durations)
        metrics[schedule] = (max(times), sum(times))
    makespan = min(metrics, key=lambda schedule: metrics[schedule][0])
    total_completion = min(metrics, key=lambda schedule: metrics[schedule][1])
    assert len(metrics) == 6
    assert metrics[makespan] == (3, 6)
    assert metrics[total_completion] == (4, 5)
    assert sum(pair[0] == 3 for pair in metrics.values()) == 1
    assert sum(pair[1] == 5 for pair in metrics.values()) == 1
    print('Exhaustive ordered worker assignments:', len(metrics))
    print('Makespan optimum:', makespan, 'with (makespan, total completion time)', metrics[makespan])
    print('Total completion optimum:', total_completion, 'with (makespan, total completion time)', metrics[total_completion])
    print('Using the total completion optimum raises makespan by exactly 1/3.')
    print('Using the makespan optimum raises total completion time by exactly 1/5.')


if __name__ == '__main__':
    main()
