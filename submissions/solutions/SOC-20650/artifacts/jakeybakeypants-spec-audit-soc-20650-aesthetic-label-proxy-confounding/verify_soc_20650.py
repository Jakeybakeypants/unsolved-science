from fractions import Fraction


def make_rows(cells):
    return [(form, theme) for form, theme, count in cells for _ in range(count)]


def predict(rows, feature):
    return [row[feature] for row in rows]


def agreement(left, right):
    assert len(left) == len(right) and left
    return Fraction(sum(a == b for a, b in zip(left, right)), len(left))


def positive_rate(labels):
    return Fraction(sum(labels), len(labels))


def main():
    # Distinct synthetic collections with the same coverage gap.
    # Bits represent hypothetical formal and thematic markers, not actual works.
    screening = make_rows([(0, 0, 50), (1, 1, 50)])
    review = make_rows([(0, 0, 100), (1, 1, 100)])
    contrast = make_rows([(0, 1, 100), (1, 0, 300)])

    for name, rows in [('Screening', screening), ('Independent review', review)]:
        labels_form_world = predict(rows, 0)
        labels_theme_world = predict(rows, 1)
        assert labels_form_world == labels_theme_world
        form_score = agreement(predict(rows, 0), labels_form_world)
        theme_score = agreement(predict(rows, 1), labels_form_world)
        assert form_score == theme_score == 1
        print(f'{name}: n={len(rows)}, observed labels identical under both rules, form accuracy={form_score:.0%}, theme accuracy={theme_score:.0%}')

    form_labels = predict(contrast, 0)
    theme_labels = predict(contrast, 1)
    discordance = 1 - agreement(form_labels, theme_labels)
    assert discordance == 1
    assert positive_rate(form_labels) == Fraction(3, 4)
    assert positive_rate(theme_labels) == Fraction(1, 4)
    print(f'Contrast set: n={len(contrast)}, label disagreement={discordance:.0%}')
    print(f'Contrast-set positive rate: form={positive_rate(form_labels):.0%}, theme={positive_rate(theme_labels):.0%}')


if __name__ == '__main__':
    main()
