from math import comb


def square_lattice_counts(max_steps):
    counts = [0] * (max_steps + 1)
    visited = {(0, 0)}
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def visit(x, y, steps):
        counts[steps] += 1
        if steps == max_steps:
            return
        for dx, dy in directions:
            neighbor = (x + dx, y + dy)
            if neighbor in visited:
                continue
            visited.add(neighbor)
            visit(*neighbor, steps + 1)
            visited.remove(neighbor)

    visit(0, 0, 0)
    return counts


def main():
    cutoff = 6
    counts = square_lattice_counts(cutoff + 1)
    differences = counts[:cutoff + 1]
    coefficients = []
    while differences:
        coefficients.append(differences[0])
        differences = [right - left for left, right in zip(differences, differences[1:])]

    def model(n):
        return sum(coefficient * comb(n, k) for k, coefficient in enumerate(coefficients))

    errors = [abs(model(n) - counts[n]) for n in range(cutoff + 1)]
    next_n = cutoff + 1
    next_error = abs(model(next_n) - counts[next_n])
    assert counts == [1, 4, 12, 36, 100, 284, 780, 2172]
    assert max(errors) == 0 and next_error == 211
    print(f'Exact checks passed: {errors.count(0)}/{len(errors)} for n=0..{cutoff}. Maximum absolute error: {max(errors)}.')
    print(f'At n={next_n}: polynomial={model(next_n)}, exact walk count={counts[next_n]}, absolute error={next_error}.')


if __name__ == '__main__':
    main()
