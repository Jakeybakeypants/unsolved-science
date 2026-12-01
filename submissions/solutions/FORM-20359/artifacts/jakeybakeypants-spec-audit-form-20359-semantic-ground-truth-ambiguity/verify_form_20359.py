from fractions import Fraction


def panel(index):
    x = 3 * index
    vertices = ((x, 0, 0), (x + 1, 0, 0), (x + 1, 1, 0), (x, 1, 0))
    faces = ((0, 1, 2), (0, 2, 3))
    return vertices, faces


def observation(document):
    geometry, roles = document
    return geometry, 'Which panel is the service access panel?'


def exact_top1(document, prediction):
    geometry, roles = document
    return int(roles[prediction] == 'service access')


def main():
    n = 8
    mesh = tuple(panel(i) for i in range(n))
    documents = tuple(
        (mesh, tuple('service access' if i == target else 'fixed cover'
                     for i in range(n)))
        for target in range(n)
    )
    observations = tuple(map(observation, documents))
    assert len(set(observations)) == 1
    assert len({doc[1] for doc in documents}) == n
    scores = tuple(tuple(exact_top1(doc, pick) for doc in documents)
                   for pick in range(n))
    assert all(sum(row) == 1 for row in scores)
    assert all(sum(column) == 1 for column in zip(*scores))
    best_uniform_mean = max(Fraction(sum(row), n) for row in scores)
    best_deterministic_worst = max(min(row) for row in scores)
    uniform_prediction_floor = min(Fraction(sum(col), n) for col in zip(*scores))
    assert best_uniform_mean == uniform_prediction_floor == Fraction(1, 8)
    assert best_deterministic_worst == 0
    print(f'Identical observable inputs: {len(set(observations))}; distinct semantic ground truths: {n}')
    print(f'Same prediction on identical input: exact score {scores[0][0]} or {scores[0][1]}, depending on ground truth')
    print(f'Best deterministic worst-case top-1 score: {best_deterministic_worst}')
    print(f'Best mean top-1 under uniformly chosen ground truth: {best_uniform_mean}')
    print(f'Uniform random prediction attains {uniform_prediction_floor} in every world, matching the upper bound')


if __name__ == '__main__':
    main()
