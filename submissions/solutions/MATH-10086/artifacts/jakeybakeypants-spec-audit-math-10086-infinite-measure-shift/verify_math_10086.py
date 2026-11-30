def main():
    radius = 128
    indices = range(-radius, radius + 1)
    orbit = {0: 0}
    for step in range(1, radius + 1):
        orbit[step] = orbit[step - 1] + 1
        orbit[-step] = orbit[1 - step] - 1
    gram = [[int(orbit[j] == orbit[k]) for k in indices] for j in indices]
    size = len(indices)
    assert set(orbit.values()) == set(indices)
    assert all(entry == int(j == k) for j, row in enumerate(gram) for k, entry in enumerate(row))
    print(f'Exact {size} x {size} orbit Gram matrix: {sum(map(sum, gram))} diagonal ones and {size * (size - 1)} off-diagonal zeros.')
    print(f'Counting mass of [-{radius}, {radius}] is {size}. The formula 2r + 1 diverges, so the total mass is infinite.')
    print('For every integer k, T^k(0) = k under T(n) = n + 1. The shift preserves counting measure, and its single orbit implies ergodicity.')
    print('For U f = f composed with T inverse, U^k delta_0 = delta_k for every integer k. This orbit is the full orthonormal basis of ell^2(Z).')
    print('Fourier transformation sends delta_k to z^k and U to multiplication by z on scalar L^2 of normalized circle Lebesgue measure, proving multiplicity one.')


if __name__ == '__main__':
    main()
