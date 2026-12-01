from fractions import Fraction


def complete_catalog(hidden_a):
    published_a, published_b = 80, 20
    hidden_b = 100 - hidden_a
    eligible_a = published_a + hidden_a
    eligible_b = published_b + hidden_b
    observed = (published_a, published_b, eligible_a + eligible_b)
    gap = Fraction(published_a, eligible_a) - Fraction(published_b, eligible_b)
    return observed, gap


def main():
    worlds = [complete_catalog(a) for a in range(101)]
    observed, positive = worlds[0]
    _, negative = worlds[-1]
    _, neutral = worlds[80]
    assert all(record == observed for record, gap in worlds)
    gaps = [gap for record, gap in worlds]
    assert positive == max(gaps) == Fraction(5, 6)
    assert negative == min(gaps) == -Fraction(5, 9)
    assert neutral == 0
    a, b, total = observed
    print(f'Identical observables: {a} published A, {b} published B, {total} eligible decisions')
    print(f'Published share of A: {a / (a + b):.1%}; overall publication rate: {(a + b) / total:.1%}')
    print('Target: publication rate for eligible A minus publication rate for eligible B')
    for hidden_a in (0, 80, 100):
        _, gap = worlds[hidden_a]
        print(f'Unpublished A={hidden_a}, B={100 - hidden_a}: gap={gap}, or {100 * float(gap):+.2f} percentage points')
    print('All 101 allocations match the observables. The sharp bounds include both signs and zero.')
    print('This is an identifiability counterexample, not an execution of the pending verifier.')


if __name__ == '__main__':
    main()
