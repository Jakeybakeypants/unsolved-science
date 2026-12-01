from fractions import Fraction


def dice_scores(predictions, references):
    counts = [(len(p & r), len(p), len(r))
              for p, r in zip(predictions, references, strict=True)]
    per_scan = [Fraction(2 * tp, pred + ref) for tp, pred, ref in counts]
    macro = sum(per_scan) / len(per_scan)
    pooled = Fraction(2 * sum(tp for tp, pred, ref in counts),
                      sum(pred + ref for tp, pred, ref in counts))
    return macro, pooled


# Two equally sized scans with focal lesion masks of different sizes.
voxels = set(range(1000))
references = ({0}, set(range(100, 200)))
submissions = {
    'A': ({0}, set(range(100, 125))),
    'B': (set(), set(range(100, 200))),
}
assert all(mask <= voxels for mask in references)
assert all(mask <= voxels for masks in submissions.values() for mask in masks)
results = {name: dice_scores(masks, references) for name, masks in submissions.items()}
a_macro, a_pooled = results['A']
b_macro, b_pooled = results['B']
assert (a_macro, a_pooled) == (Fraction(7, 10), Fraction(52, 127))
assert (b_macro, b_pooled) == (Fraction(1, 2), Fraction(200, 201))
cutoff = Fraction(3, 5)
assert a_macro > cutoff > b_macro
assert b_pooled > cutoff > a_pooled
for name, (macro, pooled) in results.items():
    print(f'{name}: mean per-scan Dice = {macro}; pooled Dice = {pooled}')
print(f'Illustrative cutoff {cutoff}: mean per-scan Dice accepts only A; pooled Dice accepts only B.')
print('The same masks reverse rank under two exact reductions, with no rounding or empty-reference cases.')
