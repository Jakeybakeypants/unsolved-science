from fractions import Fraction as F


def transport(swap, steps):
    # Both models start in a source compartment and share one loading step.
    # Loading puts half the tracer outside the target and half inside it.
    outside, inside = F(1, 2), F(1, 2)
    never_arrived = outside
    occupancy = [F(0), inside]
    for _ in range(steps):
        outside, inside = (
            (1 - swap) * outside + swap * inside,
            swap * outside + (1 - swap) * inside,
        )
        never_arrived *= 1 - swap
        assert outside >= 0 and inside >= 0 and outside + inside == 1
        occupancy.append(inside)
    return occupancy, 1 - never_arrived


slow, slow_arrival = transport(F(1, 16), 4)
fast, fast_arrival = transport(F(3, 8), 4)
assert slow == fast == [F(0)] + [F(1, 2)] * 5
assert slow_arrival == F(80447, 131072)
assert fast_arrival == F(7567, 8192)
assert fast_arrival - slow_arrival == F(40625, 131072)
cutoff = F(3, 4)
assert slow_arrival < cutoff < fast_arrival
print('Exact occupancy at every step, both models:', ', '.join(map(str, slow)))
print('Ever arrived, slow exchange:', slow_arrival)
print('Ever arrived, fast exchange:', fast_arrival)
print('Absolute arrival gap:', fast_arrival - slow_arrival)
print('Illustrative 3/4 arrival criterion: slow FAIL, fast PASS')
print('This demonstrates specification ambiguity, not acceptance by a deployed verifier.')
