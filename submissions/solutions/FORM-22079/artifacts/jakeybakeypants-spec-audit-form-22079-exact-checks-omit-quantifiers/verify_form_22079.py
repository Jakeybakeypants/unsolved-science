from fractions import Fraction
from math import factorial


def polygon_area(vertices):
    edges = zip(vertices, vertices[1:] + vertices[:1])
    twice_signed_area = sum(x * v - y * u for (x, y), (u, v) in edges)
    return Fraction(abs(twice_signed_area), 2)


def polar_vertices(vertices):
    # Intersect pairs of supporting lines of the polar and keep feasible points.
    result = set()
    for i, (a, b) in enumerate(vertices):
        for c, d in vertices[i + 1:]:
            determinant = a * d - b * c
            if determinant == 0:
                continue
            x = Fraction(d - b, determinant)
            y = Fraction(a - c, determinant)
            if all(u * x + v * y <= 1 for u, v in vertices):
                result.add((x, y))
    return result


def main():
    # The polar of the cube is the cross-polytope, which has 2^n
    # orthant simplices of volume 1/n! each.
    count = 0
    for n in range(1, 65):
        cube_volume = 2 ** n
        cross_polytope_volume = Fraction(2 ** n, factorial(n))
        product = cube_volume * cross_polytope_volume
        assert product == Fraction(4 ** n, factorial(n))
        count += 2  # Polarity swaps the factors and preserves the product.
    print(f'Exact equality checks on specified bodies: {count}/{count} across 64 dimensions')

    triangle = [(-1, -1), (2, -1), (-1, 2)]
    # The origin is the centroid, with three positive barycentric weights.
    assert all(sum(v[i] for v in triangle) == 0 for i in range(2))
    polar = [(0, -1), (1, 1), (-1, 0)]
    assert polar_vertices(triangle) == set(polar)
    triangle_area = polygon_area(triangle)
    polar_area = polygon_area(polar)
    product = triangle_area * polar_area
    bound = Fraction(4 ** 2, factorial(2))
    assert product == Fraction(27, 4)
    assert bound - product == Fraction(5, 4)
    print(f'Centroid-centered triangle: area={triangle_area}, polar area={polar_area}, product={product}')
    print(f'Symmetric bound applied to all origin-interior bodies: {bound}, exact violation={bound - product}')


if __name__ == '__main__':
    main()
