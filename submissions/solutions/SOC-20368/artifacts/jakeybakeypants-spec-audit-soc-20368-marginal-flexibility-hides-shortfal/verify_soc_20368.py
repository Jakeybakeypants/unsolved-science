from itertools import product

# Each row lists the products a unit-capacity machine can make in one period.
clustered = ((0, 1), (0, 1), (2, 3), (2, 3))
overlapping = ((0, 1), (1, 2), (2, 3), (3, 0))
demand = (2, 1, 0, 0)


def feasible_outputs(layout):
    outputs = set()
    for assignment in product(*[(-1,) + choices for choices in layout]):
        outputs.add(tuple(assignment.count(item) for item in range(4)))
    return outputs


def exact_metrics(layout, outputs):
    return (
        tuple(max(output[item] for output in outputs) for item in range(4)),
        max(map(sum, outputs)),
        tuple(map(len, layout)),
    )


def min_shortfall(outputs):
    return min(
        sum(max(0, required - produced) for required, produced in zip(demand, output))
        for output in outputs
    )


def main():
    clustered_outputs = feasible_outputs(clustered)
    overlapping_outputs = feasible_outputs(overlapping)
    clustered_metrics = exact_metrics(clustered, clustered_outputs)
    overlapping_metrics = exact_metrics(overlapping, overlapping_outputs)
    assert clustered_metrics == overlapping_metrics == ((2, 2, 2, 2), 4, (2, 2, 2, 2))
    assert min_shortfall(clustered_outputs) == 1
    assert min_shortfall(overlapping_outputs) == 0
    assert demand not in clustered_outputs and demand in overlapping_outputs
    scenarios = {mix for mix in product(range(3), repeat=4) if sum(mix) <= 4}
    assert clustered_outputs <= scenarios and overlapping_outputs <= scenarios
    print(f'Identical exact metrics: product maxima, total throughput, machine option counts = {clustered_metrics}')
    print(f'Joint demand {demand}: clustered shortfall = 1 unit, overlapping shortfall = 0 units')
    print(f'Exactly feasible demand mixes among {len(scenarios)} scenarios: clustered = {len(clustered_outputs)}, overlapping = {len(overlapping_outputs)}')


if __name__ == '__main__':
    main()
