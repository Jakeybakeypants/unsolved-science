from statistics import mean


def rotate(values):
    return values[1:] + values[:1]


def marginal_report(world):
    return {policy: (tuple(sorted(t for t, d in trials)),
                     tuple(sorted(d for t, d in trials)))
            for policy, trials in world.items()}


def missed_deadline_rate(trials):
    return mean(t > d for t, d in trials)


def main():
    # Synthetic simulator trials. All times are in milliseconds from the alert.
    # Each deadline is the latest effective intervention time for that trial.
    deadlines = (1500, 2500, 3500, 4500)
    a = (1000, 2000, 3000, 4000)
    b = (1100, 2100, 3100, 4100)
    world_1 = {'A': tuple(zip(a, deadlines)),
               'B': tuple(zip(rotate(b), deadlines))}
    world_2 = {'A': tuple(zip(rotate(a), deadlines)),
               'B': tuple(zip(b, deadlines))}
    report = marginal_report(world_1)
    assert report == marginal_report(world_2)
    print('Both worlds have identical complete policy-specific marginal distributions:')
    for policy, (times, limits) in report.items():
        print(f'  {policy}: intervention times={times}, deadlines={limits}, mean time={mean(times):.0f} ms')
    rates = []
    for i, world in enumerate((world_1, world_2), start=1):
        ra = missed_deadline_rate(world['A'])
        rb = missed_deadline_rate(world['B'])
        rates.append((ra, rb))
        print(f'World {i}: A misses {ra:.0%}, B misses {rb:.0%}; A minus B = {100 * (ra - rb):+.0f} percentage points')
    assert rates == [(0.0, 0.75), (0.75, 0.0)]
    print('PROOF: A is 100 ms faster on average in both worlds, yet the deadline-miss ranking reverses.')


if __name__ == '__main__':
    main()
