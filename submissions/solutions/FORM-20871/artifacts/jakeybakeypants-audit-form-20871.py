"""Check why dropping the induced-kite exclusion changes the claim."""
import argparse
from itertools import combinations, permutations
import json
from urllib.error import URLError
from urllib.request import urlopen


DOI = "10.1142/s1793557126501147"
TITLE = "optimal chromatic bounds to two open problems on p5-free graphs"
PATH = {(0, 1), (1, 2), (2, 3), (3, 4)}
KITE = {(0, 1), (1, 2), (2, 3), (1, 4), (2, 4), (3, 4)}


def check_openalex():
    with urlopen(f"https://api.openalex.org/works/https://doi.org/{DOI}", timeout=15) as response:
        work = json.load(response)
    title = work["display_name"].casefold().replace("$", "").replace("₅", "5")
    if work["doi"].lower() != f"https://doi.org/{DOI}" or title != TITLE:
        raise ValueError("Unexpected OpenAlex DOI or title")
    print(f"OpenAlex confirmed {DOI}")


def cyclic_neighbors(a, b):
    return (a - b) % 5 in (1, 4)


def adjacent(a, b):
    block_a, within_a = a
    block_b, within_b = b
    if block_a == block_b:
        return cyclic_neighbors(within_a, within_b)
    return cyclic_neighbors(block_a, block_b)


def induced_matches(vertices, edges):
    pairs = tuple(combinations(range(5), 2))
    for subset in combinations(vertices, 5):
        for order in permutations(subset):
            if all(adjacent(order[i], order[j]) == ((i, j) in edges) for i, j in pairs):
                yield order
                break


def check_witness():
    # Substitute C5 into two nonadjacent vertices of an outer C5.
    blocks = (5, 1, 5, 1, 1)
    vertices = [(block, index) for block, size in enumerate(blocks) for index in range(size)]
    if next(induced_matches(vertices, PATH), None) is not None:
        raise ValueError("Witness contains an induced P5")
    kite = next(induced_matches(vertices, KITE), None)
    if kite is None:
        raise ValueError("Witness must contain an induced kite")

    if not any(all(adjacent(a, b) for a, b in combinations(s, 2))
               for s in combinations(vertices, 3)):
        raise ValueError("Missing triangle")
    if any(all(adjacent(a, b) for a, b in combinations(s, 2))
           for s in combinations(vertices, 4)):
        raise ValueError("Unexpected 4-clique")

    # Each C5 block requires at least three distinct colors and each
    # singleton needs one. A color is present on at most two blocks,
    # since its block support is independent in the outer cycle.
    for block in (0, 2):
        local_vertices = [v for v in vertices if v[0] == block]
        if not all(adjacent(local_vertices[i], local_vertices[(i + 1) % 5])
                   for i in range(5)):
            raise ValueError("Missing odd cycle for the color lower bound")
    if any(not any(cyclic_neighbors(a, b) for a, b in combinations(s, 2))
           for s in combinations(range(5), 3)):
        raise ValueError("A color could occur in three blocks")
    lower_bound = (sum(3 if size == 5 else 1 for size in blocks) + 1) // 2
    palettes = ([0, 1, 0, 1, 2], [4], [0, 2, 0, 2, 3], [1], [3])
    colors = {v: palettes[v[0]][v[1]] for v in vertices}
    if len(set(colors.values())) != lower_bound or any(
        adjacent(a, b) and colors[a] == colors[b] for a, b in combinations(vertices, 2)
    ):
        raise ValueError("Invalid optimal coloring")
    if lower_bound <= 3 * 3 // 2:
        raise ValueError("Witness must exceed floor(3*omega/2)")
    print(f"n={len(vertices)}, omega=3, chi={lower_bound}, floor(3*omega/2)=4")
    print(f"Induced P5 absent. Induced kite in labeled order: {kite}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    check_witness()
    if not args.offline:
        try:
            check_openalex()
        except (URLError, TimeoutError, KeyError, ValueError) as error:
            parser.exit(1, f"Live OpenAlex check failed: {error}\n")


if __name__ == "__main__":
    main()
