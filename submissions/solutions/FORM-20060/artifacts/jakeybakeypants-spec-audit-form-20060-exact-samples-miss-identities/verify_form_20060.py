from math import factorial, prod


def exact_sample_check(polynomial, points):
    return all(polynomial(point) == 0 for point in points)


def main():
    points = tuple(range(-32, 33))
    degree = len(points)

    def zero(_point):
        return 0

    def counterfeit(point):
        return prod(point - root for root in points)

    true_accepts = exact_sample_check(zero, points)
    false_accepts = exact_sample_check(counterfeit, points)
    witness = max(points) + 1
    discrepancy = counterfeit(witness) - zero(witness)

    assert true_accepts and false_accepts
    assert discrepancy == factorial(degree) > 0
    assert exact_sample_check(zero, (*points, witness))
    assert not exact_sample_check(counterfeit, (*points, witness))

    print(f'Exact integer checks: {len(points)}')
    print(f'True identity accepted: {true_accepts}')
    print(f'False identity accepted: {false_accepts}')
    print(f'False candidate degree: {degree}')
    print(f'At x = {witness}, the exact discrepancy is {degree}! = {discrepancy}')
    print('Adding the 66th distinct check rejects the false candidate.')


if __name__ == '__main__':
    main()
