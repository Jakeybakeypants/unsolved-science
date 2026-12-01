from fractions import Fraction
from itertools import product

# Binary style, business context, and outcome are synthetic.
# Each table gives the success probability under an assigned style and context.
cells = tuple(product((0, 1), repeat=2))
probabilities = (Fraction(1, 5), Fraction(4, 5))
style_model = {(style, context): probabilities[style] for style, context in cells}
context_model = {(style, context): probabilities[context] for style, context in cells}
trials_per_cell = 100


def observed_counts(model):
    counts = {}
    for style, context in cells:
        if style == context:
            successes = int(trials_per_cell * model[style, context])
            counts[style, context] = (trials_per_cell - successes, successes)
    return counts


def style_contrast(model):
    return sum(model[1, context] - model[0, context] for context in (0, 1)) / 2


def screening_accuracy(counts):
    correct = sum(outcome_counts[style] for (style, context), outcome_counts in counts.items())
    total = sum(sum(outcome_counts) for outcome_counts in counts.values())
    return Fraction(correct, total)


style_counts = observed_counts(style_model)
context_counts = observed_counts(context_model)
assert style_counts == context_counts
accuracy = screening_accuracy(style_counts)
assert accuracy == Fraction(4, 5)
assert style_contrast(style_model) == Fraction(3, 5)
assert style_contrast(context_model) == 0
print(f'Identical observed counts (failures, successes): {style_counts}')
print(f'Accuracy of predicting outcome from style in either model: {accuracy:.1%}')
for label, model in [('Style-driven', style_model), ('Context-driven', context_model)]:
    print(f'{label} model: context-standardized style contrast = {float(style_contrast(model)):+.0%}')
    print(f'  Success probabilities after crossing style and context: {[(cell, str(model[cell])) for cell in cells]}')
