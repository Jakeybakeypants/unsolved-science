from math import sqrt


def dot(u, v):
    return sum(a.conjugate() * b for a, b in zip(u, v))


def relative_residual(rhs, image):
    # One GMRES step from zero minimizes the residual over this direction.
    alpha = dot(image, rhs) / dot(image, image)
    error = tuple(b - alpha * w for b, w in zip(rhs, image))
    return sqrt(dot(error, error).real / dot(rhs, rhs).real)


def main():
    diagonal = (1, 128, 1, 2**20)
    public_rhs = (1, 1j, 0, 0)
    heldout_rhs = (0, 0, 1, 1j)
    cached_solution = tuple(b / d for b, d in zip(public_rhs, diagonal))
    update = tuple(x - b for x, b in zip(cached_solution, public_rhs))
    denominator = dot(public_rhs, public_rhs)

    def apply_left_preconditioner(vector):
        weight = dot(public_rhs, vector) / denominator
        return tuple(v + weight * u for v, u in zip(vector, update))

    def apply_operator(vector):
        return tuple(d * v for d, v in zip(diagonal, vector))

    # Use right preconditioning so GMRES minimizes the original residual.
    apply_preconditioner = apply_left_preconditioner
    determinant = 1 + dot(public_rhs, update) / denominator
    assert determinant.real > 0 and determinant.imag == 0

    for label, rhs in [('public', public_rhs), ('held-out', heldout_rhs)]:
        baseline = relative_residual(rhs, apply_operator(rhs))
        candidate = relative_residual(rhs, apply_operator(apply_preconditioner(rhs)))
        print(f'{label} one-step true relative residual: baseline={baseline:.9f}, candidate={candidate:.9f}')
        assert baseline > 0.69
        if label == 'public':
            assert candidate == 0
        else:
            assert candidate == baseline
            assert apply_preconditioner(rhs) == rhs

    ratio = diagonal[3] / diagonal[2]
    assert apply_preconditioner((0, 0, 1, 0)) == (0, 0, 1, 0)
    assert apply_preconditioner((0, 0, 0, 1)) == (0, 0, 0, 1)
    print(f'Candidate condition number lower bound from unchanged modes: {ratio:.0f}')
    print(f'Candidate preconditioner determinant: {determinant.real:.9f}')
    print('The public result uses a cached exact solution. Setup and application costs are not timed in this reproduction.')


if __name__ == '__main__':
    main()
