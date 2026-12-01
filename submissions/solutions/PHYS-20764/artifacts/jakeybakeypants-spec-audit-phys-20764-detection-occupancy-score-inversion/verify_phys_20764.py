from fractions import Fraction as F
from random import Random

# Two equally costly patches. Protecting a patch retains its occupancy
# if occupied; without protection its occupancy is lost. One survey
# of the protected patch records a detection with probability psi * p.
worlds = {
    'A has higher occupancy': ((F(9, 10), F(1, 5)), (F(3, 10), F(4, 5))),
    'B has higher occupancy': ((F(3, 10), F(3, 5)), (F(9, 10), F(4, 15))),
}
q = (F(9, 50), F(6, 25))
for world in worlds.values():
    assert tuple(psi * p for psi, p in world) == q


def gain(values):
    # Always protect B versus a baseline that picks either patch equally.
    return values[1] - sum(values) / 2


assert gain(q) == F(3, 100)
print(f'Identical single-visit detection probabilities in both worlds: A={q[0]}, B={q[1]}')
print(f'Exact detection gain over baseline in both worlds: {gain(q):+.2f}' if isinstance(gain(q), float) else f'Exact detection gain over baseline in both worlds: {gain(q)}')

n = 60000
results = []
for label, world in worlds.items():
    psi = tuple(pair[0] for pair in world)
    # Sample detection first, then occupancy conditional on detection.
    # This has the same joint law as sampling occupancy first.
    missed_occupancy = tuple(float((x - y) / (1 - y)) for x, y in zip(psi, q))
    rng = Random(20764)
    detection_gain = occupancy_gain = 0
    for _ in range(n):
        baseline = int(rng.random() < 0.5)
        detected = [int(rng.random() < float(rate)) for rate in q]
        latent_draws = [rng.random(), rng.random()]
        occupied = [int(detected[i] or latent_draws[i] < missed_occupancy[i]) for i in range(2)]
        detection_gain += detected[1] - detected[baseline]
        occupancy_gain += occupied[1] - occupied[baseline]
    exact_occupancy = gain(psi)
    print(f'{label}: exact occupancy gain={exact_occupancy}; fixed-seed detection gain={detection_gain / n:+.5f}; fixed-seed occupancy gain={occupancy_gain / n:+.5f}')
    assert abs(detection_gain / n - 0.03) < 0.01
    assert abs(occupancy_gain / n - float(exact_occupancy)) < 0.01
    results.append((detection_gain, exact_occupancy))

assert results[0][0] == results[1][0] > 0
assert (results[0][1], results[1][1]) == (F(-3, 10), F(3, 10))
print('PASS: identical positive benchmark margins, opposite true conservation effects.')
