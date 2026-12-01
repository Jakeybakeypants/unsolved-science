from fractions import Fraction


def waste_intensities(raw_feed, intermediate, product):
    assert raw_feed >= intermediate >= product > 0
    upstream_waste = raw_feed - intermediate
    manufacturing_waste = intermediate - product
    total_waste = upstream_waste + manufacturing_waste
    assert product + total_waste == raw_feed
    return Fraction(manufacturing_waste, product), Fraction(total_waste, product)


def main():
    product = 100
    baseline = waste_intensities(125, 120, product)
    candidate = waste_intensities(152, 102, product)
    print(f'Both routes deliver {product} kg of equivalent product in the model.')
    for index, boundary in enumerate(('Manufacturing only', 'Upstream plus manufacturing')):
        reference, result = baseline[index], candidate[index]
        change = 100 * (result / reference - 1)
        print(f'{boundary}: baseline={float(reference):.2f}, candidate={float(result):.2f} kg waste/kg product, change={float(change):+.0f}%, beats baseline={result < reference}')
    assert candidate[0] / baseline[0] == Fraction(1, 10)
    assert candidate[1] / baseline[1] == Fraction(52, 25)
    assert candidate[0] < baseline[0] and candidate[1] > baseline[1]


if __name__ == '__main__':
    main()
