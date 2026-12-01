from fractions import Fraction


def population_trace(initial_count, divisions, deaths):
    assert len(divisions) == len(deaths)
    trace = [initial_count]
    for division_count, death_count in zip(divisions, deaths):
        assert division_count >= 0 and death_count >= 0
        assert division_count + death_count <= trace[-1]
        trace.append(trace[-1] + division_count - death_count)
    return trace


def main():
    intervals = 20
    initial_count = 1000
    quiet_divisions = [0] * intervals
    quiet_deaths = [0] * intervals
    active_divisions = [100] * intervals
    active_deaths = [100] * intervals
    reference = population_trace(initial_count, active_divisions, active_deaths)
    for name, divisions, deaths in (
        ('no turnover', quiet_divisions, quiet_deaths),
        ('balanced turnover', active_divisions, active_deaths),
    ):
        predicted = population_trace(initial_count, divisions, deaths)
        mse = Fraction(sum((a - b) ** 2 for a, b in zip(predicted, reference)), len(reference))
        print(f'{name}: {len(reference)} count observations, count MSE={mse}, divisions={sum(divisions)}, deaths={sum(deaths)}')
        assert mse == 0
    event_error = sum(active_divisions) + sum(active_deaths)
    assert event_error == 4000
    print(f'An exact count fit can miss {event_error} cumulative division and death events in this synthetic example.')


if __name__ == '__main__':
    main()
