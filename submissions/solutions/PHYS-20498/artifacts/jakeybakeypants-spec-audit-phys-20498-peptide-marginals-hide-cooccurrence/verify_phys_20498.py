def measure(rows, abundances):
    return tuple(
        sum(weight * amount for weight, amount in zip(row, abundances, strict=True))
        for row in rows
    )


# Columns represent intact forms 00, 10, 01, 11 at two binary modification sites.
# Complete digestion separates the sites onto different peptides.
# Rows measure calibrated molar amounts for A0, A1, B0, and B1.
peptide_rows = (
    (1, 0, 1, 0),
    (0, 1, 0, 1),
    (1, 1, 0, 0),
    (0, 0, 1, 1),
)
mixture_a = (45, 5, 5, 45)
mixture_b = (5, 45, 45, 5)
observed_a = measure(peptide_rows, mixture_a)
observed_b = measure(peptide_rows, mixture_b)
assert sum(mixture_a) == sum(mixture_b) == 100
assert observed_a == observed_b == (50, 50, 50, 50)

null_direction = (1, -1, -1, 1)
assert measure(peptide_rows, null_direction) == (0, 0, 0, 0)

# This additional measurement distinguishes the jointly modified form.
linking_row = ((0, 0, 0, 1),)
linked_a, = measure(linking_row, mixture_a)
linked_b, = measure(linking_row, mixture_b)
assert linked_a - linked_b == 40

print(f'Peptide readouts (A0, A1, B0, B1): {observed_a} and {observed_b}')
print('Absolute peptide residual for mixture B fitted to mixture A: 0')
print(f'Doubly modified intact protein: {linked_a}% versus {linked_b}%')
print(f'Intact co-occurrence error despite exact peptide fit: {linked_a - linked_b} percentage points')
