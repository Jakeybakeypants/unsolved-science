def risk(allele):
    return (1 + 2 * allele) / 4


def cohort(genotypes, causal_marker):
    rows = []
    for genotype in genotypes:
        positives = int(4 * risk(genotype[causal_marker]))
        rows.extend((genotype, int(i < positives)) for i in range(4))
    return rows


def brier(rows, predict):
    return sum((predict(g) - y) ** 2 for g, y in rows) / len(rows)


linked = ((0, 0), (1, 1))
recombinant = ((0, 1), (1, 0))
linked_a = cohort(linked, 0)
linked_b = cohort(linked, 1)
assert linked_a == linked_b

predict_a = lambda g: risk(g[0])
predict_b = lambda g: risk(g[1])
constant = lambda g: 0.5

scores = tuple(brier(linked_a, p) for p in (constant, predict_a, predict_b))
assert scores == (0.25, 0.1875, 0.1875)
print('Linked test Brier: constant={:.4f}, A-only={:.4f}, B-only={:.4f}'.format(*scores))
print('Both models improve on the illustrative baseline by {:.1%}.'.format(1 - scores[1] / scores[0]))

for cause, label in enumerate(('A', 'B')):
    rows = cohort(recombinant, cause)
    scores = tuple(brier(rows, p) for p in (predict_a, predict_b))
    contrast = risk((1, 0)[cause]) - risk((0, 1)[cause])
    assert scores == ((0.1875, 0.4375) if cause == 0 else (0.4375, 0.1875))
    assert contrast == (0.5 if cause == 0 else -0.5)
    print('Recombinant test, causal locus {}: A-only Brier={:.4f}, B-only Brier={:.4f}, risk contrast={:+.2f}'.format(label, *scores, contrast))
