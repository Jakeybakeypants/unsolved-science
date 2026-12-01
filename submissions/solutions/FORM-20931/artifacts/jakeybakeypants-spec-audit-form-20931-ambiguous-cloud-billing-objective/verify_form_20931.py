def pareto_front(points):
    front = set()
    for name, point in points.items():
        if not any(
            all(other_value <= value for other_value, value in zip(other, point))
            and other != point
            for other in points.values()
        ):
            front.add(name)
    return front


def main():
    runtime = 2
    # Each VM can run the entire job in two seconds. Costs are integer credits.
    machines = {'A': (1, 10), 'B': (3, 1)}
    prorated = {}
    billed = {}
    for name, (rate, quantum) in machines.items():
        prorated[name] = (runtime, rate * runtime)
        billing_blocks = (runtime + quantum - 1) // quantum
        billed[name] = (runtime, rate * quantum * billing_blocks)

    prorated_front = pareto_front(prorated)
    billed_front = pareto_front(billed)
    assert prorated == {'A': (2, 2), 'B': (2, 6)}
    assert billed == {'A': (2, 10), 'B': (2, 6)}
    assert prorated_front == {'A'} and billed_front == {'B'}
    assert prorated_front.isdisjoint(billed_front)
    print(f'Prorated cost, (seconds, credits): {prorated}; Pareto front: {sorted(prorated_front)}')
    print(f'Billed cost, (seconds, credits): {billed}; Pareto front: {sorted(billed_front)}')
    extra_cost = billed['A'][1] - billed['B'][1]
    print(f'Prorated optimum A costs {extra_cost} extra billed credits at identical makespan')


if __name__ == '__main__':
    main()
