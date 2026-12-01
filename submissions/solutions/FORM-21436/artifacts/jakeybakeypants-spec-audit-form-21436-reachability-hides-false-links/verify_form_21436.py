from fractions import Fraction


def reachable_pairs(nodes, edges):
    outgoing = {node: set() for node in nodes}
    for source, target in edges:
        outgoing[source].add(target)
    result = set()
    for source in nodes:
        seen = set()
        pending = list(outgoing[source])
        while pending:
            target = pending.pop()
            if target not in seen:
                seen.add(target)
                pending.extend(outgoing[target])
        result.update((source, target) for target in seen)
    return result


def scores(predicted, reference):
    hits = len(predicted & reference)
    return (
        Fraction(hits, len(predicted)),
        Fraction(hits, len(reference)),
        Fraction(2 * hits, len(predicted) + len(reference)),
    )


def main():
    size = 64
    requirements = [f'R{i}' for i in range(size)]
    tests = [f'T{i}' for i in range(size)]
    design = 'shared-design'
    nodes = requirements + [design] + tests
    # Direct edges denote individually reviewed links in this fixture.
    direct = {(r, design) for r in requirements}
    direct.update((design, t) for t in tests)
    direct.add((requirements[0], tests[0]))
    all_req_test = {(r, t) for r in requirements for t in tests}
    inflated = direct | all_req_test

    ref_paths = reachable_pairs(nodes, direct)
    candidate_paths = reachable_pairs(nodes, inflated)
    assert ref_paths == candidate_paths
    assert len(ref_paths) == 4224
    assert len(inflated - direct) == 4095
    assert scores(candidate_paths, ref_paths) == (1, 1, 1)
    req_test_precision = scores(inflated & all_req_test, direct & all_req_test)[0]
    assert req_test_precision == Fraction(1, 4096)

    print(f'Exact reachability match: {len(ref_paths)} pairs; precision = recall = F1 = 1')
    print(f'False direct links: {len(inflated - direct)} of {len(inflated)} predicted')
    precision, recall, f1 = scores(inflated, direct)
    print(f'Direct-edge check: precision = {precision}, recall = {recall}, F1 = {f1}')
    print(f'Direct requirement-to-test precision: {req_test_precision}')


if __name__ == '__main__':
    main()
