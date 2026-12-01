from fractions import Fraction


def area(vertices):
    edges = zip(vertices, vertices[1:] + vertices[:1])
    return abs(sum(x * v - y * u for (x, y), (u, v) in edges)) / 2


def polar(vertices):
    result = []
    for (x, y), (u, v) in zip(vertices, vertices[1:] + vertices[:1]):
        determinant = x * v - y * u
        result.append(((v - y) / determinant, (x - u) / determinant))
    return result


def volume_product(points, center=(0, 0)):
    cx, cy = center
    vertices = [(Fraction(x) - cx, Fraction(y) - cy) for x, y in points]
    return area(vertices) * area(polar(vertices))


square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
triangle = [(-1, -1), (2, -1), (-1, 2)]
symmetric_bound = Fraction(8)
centered = volume_product(square)
translated_origin = volume_product(square, (Fraction(1, 2), 0))
nonsymmetric = volume_product(triangle)
assert centered == symmetric_bound
assert translated_origin == Fraction(32, 3)
assert nonsymmetric == Fraction(27, 4) < symmetric_bound
print(f'Centered square product: {centered}')
print(f'Same square with an off-center polar origin: {translated_origin}')
print(f'Exact increase from changing only the polar origin: {translated_origin - centered}')
print(f'Centroid-centered triangle product: {nonsymmetric}')
print(f'Triangle product minus the planar symmetric bound: {nonsymmetric - symmetric_bound}')
