from random import Random

RADIUS_SUM_SQUARED = 4
N = 1000


def sampled_overlap(p, q):
    return tuple(x*x + y*y <= RADIUS_SUM_SQUARED for x, y in (p, q))


def swept_overlap(p, q):
    # Exact closest-approach test for linear relative motion, using integers.
    x, y = p
    dx, dy = q[0] - x, q[1] - y
    speed2 = dx*dx + dy*dy
    start2 = x*x + y*y
    dot = x*dx + y*dy
    if dot >= 0:
        return start2 <= RADIUS_SUM_SQUARED
    if -dot >= speed2:
        return q[0]*q[0] + q[1]*q[1] <= RADIUS_SUM_SQUARED
    return start2*speed2 - dot*dot <= RADIUS_SUM_SQUARED*speed2


def main():
    rng = Random(20328)
    cases = []
    for _ in range(N):
        a, b = rng.randint(8, 64), rng.randint(8, 64)
        cases.extend([
            ((-a, 0), (b, 0), (False, False), True, 'crossing'),
            ((-a, 3), (b, 3), (False, False), False, 'near miss'),
            ((-1, 1), (1, 1), (True, True), True, 'visible contact'),
        ])
    rng.shuffle(cases)
    frame_correct = true_positives = false_positives = positives = crossings_missed = 0
    for p, q, frame_truth, interval_truth, kind in cases:
        frames = sampled_overlap(p, q)
        frame_correct += sum(a == b for a, b in zip(frames, frame_truth))
        continuous = swept_overlap(p, q)
        assert continuous == interval_truth, kind
        endpoint_only = any(frames)
        positives += continuous
        true_positives += endpoint_only and continuous
        false_positives += endpoint_only and not continuous
        crossings_missed += kind == 'crossing' and not endpoint_only
    frame_total = 2 * len(cases)
    print(f'Endpoint labels correct: {frame_correct}/{frame_total} ({frame_correct/frame_total:.1%})')
    print(f'Swept-contact recall: {true_positives}/{positives} ({true_positives/positives:.1%}); false positives: {false_positives}')
    print(f'Interior-only collisions missed: {crossings_missed}/{N}')
    print(f'Swept closest-approach evaluations: endpoint-only 0, exact oracle {len(cases)}')
    assert (frame_correct, positives, true_positives, false_positives, crossings_missed) == (6*N, 2*N, N, 0, N)


if __name__ == '__main__':
    main()
