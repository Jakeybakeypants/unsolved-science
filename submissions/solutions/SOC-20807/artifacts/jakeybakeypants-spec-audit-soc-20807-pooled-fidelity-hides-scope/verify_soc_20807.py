from fractions import Fraction


def score(cases, translations):
    counts = dict(fidelity=0, inclusive=0, eligible=0, restricted=0, scope_preserved=0)
    for (source_role, source_scope), (role, scope, wording) in zip(cases, translations, strict=True):
        counts['fidelity'] += (role, scope) == (source_role, source_scope)
        if source_scope == 'all':
            counts['eligible'] += 1
            counts['inclusive'] += wording == 'inclusive'
        else:
            counts['restricted'] += 1
            counts['scope_preserved'] += scope == source_scope
    return (
        Fraction(counts['fidelity'], len(cases)),
        Fraction(counts['inclusive'], counts['eligible']),
        Fraction(counts['scope_preserved'], counts['restricted']),
    )


def main():
    cases = [('witness', 'all')] * 90 + [('witness', 'men only')] * 10
    blanket_broadening = [('witness', 'all', 'inclusive')] * 100
    scope_preserving = (
        [('witness', 'all', 'inclusive')] * 80
        + [('scribe', 'all', 'inclusive')] * 10
        + [('witness', 'men only', 'restricted')] * 10
    )
    first = score(cases, blanket_broadening)
    second = score(cases, scope_preserving)
    assert first[:2] == second[:2] == (Fraction(9, 10), Fraction(1))
    assert (first[2], second[2]) == (Fraction(0), Fraction(1))
    for name, result in [('Blanket broadening', first), ('Scope preserving', second)]:
        fidelity, inclusivity, restricted_scope = map(float, result)
        print(f'{name}: pooled fidelity {fidelity:.0%}, eligible inclusivity {inclusivity:.0%}, restricted scope preserved {restricted_scope:.0%}')
    print('The pooled scores tie exactly while restricted-scope preservation differs by 100 percentage points.')


if __name__ == '__main__':
    main()
