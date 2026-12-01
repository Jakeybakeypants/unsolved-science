from collections import defaultdict
from fractions import Fraction as F
from itertools import product


def paired_law(origins, intrinsic):
    law = defaultdict(F)
    for ready, err_left, err_right in product((0, 1), repeat=3):
        weight = (F(4, 5) if ready else F(1, 5))
        for error in (err_left, err_right):
            weight *= F(1, 100) if error else F(99, 100)
        cues = origins if intrinsic else (0, 1)
        observed = ((ready * cues[0]) ^ err_left, (ready * cues[1]) ^ err_right)
        law[observed] += weight
    assert sum(law.values()) == 1
    return dict(law)


def marginals(law):
    return tuple(sum(weight * y[i] for y, weight in law.items()) for i in (0, 1))


def brier(law, prediction):
    return sum(weight * sum((prediction[i] - y[i]) ** 2 for i in (0, 1)) / 2 for y, weight in law.items())


native_intrinsic = paired_law((0, 1), True)
native_positional = paired_law((0, 1), False)
assert native_intrinsic == native_positional
p = marginals(native_intrinsic)
pooled = sum(p) / 2
baseline_loss = brier(native_intrinsic, (pooled, pooled))
loss = brier(native_intrinsic, p)
assert loss == brier(native_positional, p)
assert baseline_loss - loss == F(2401, 15625)

left, right = marginals(paired_law((1, 0), True))
intrinsic_contrast = right - left
left, right = marginals(paired_law((1, 0), False))
positional_contrast = right - left
assert intrinsic_contrast == -F(98, 125)
assert positional_contrast == F(98, 125)

print('Exact native paired distribution, ordered by left and right readouts:')
for outcome, weight in sorted(native_intrinsic.items()):
    print(f'  {outcome}: {float(weight):.6f} under both mechanisms')
print(f'Native right activity = {float(p[1]):.6f}; left activity = {float(p[0]):.6f}')
print(f'Illustrative side-blind Brier baseline = {float(baseline_loss):.6f}')
print(f'Both mechanisms score {float(loss):.6f}; improvement = {float(baseline_loss - loss):.6f}')
print(f'Swapped-origin right-minus-left activity: intrinsic {float(intrinsic_contrast):+.6f}, positional {float(positional_contrast):+.6f}')
print('This is an exact synthetic identifiability test, not a run of the pending verifier.')
