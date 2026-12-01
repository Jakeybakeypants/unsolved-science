def circle(component):
    # Model R/3Z with three unit edges. Each edge record stores
    # its endpoints, the base chart derivative dq/dt, and fiber p.
    return tuple(((component, i), (component, (i + 1) % 3), 1, 0)
                 for i in range(3))


def h0_rank(edges):
    # The graph and its geometric realization have the same components.
    neighbors = {}
    for u, v, _, _ in edges:
        neighbors.setdefault(u, set()).add(v)
        neighbors.setdefault(v, set()).add(u)
    unseen = set(neighbors)
    rank = 0
    while unseen:
        stack = [unseen.pop()]
        rank += 1
        while stack:
            for v in neighbors[stack.pop()]:
                if v in unseen:
                    unseen.remove(v)
                    stack.append(v)
    return rank


def main():
    # The base is two disjoint smooth circles. The full zero section
    # uses both labels. The witness uses the zero section over label 0.
    zero = circle(0) + circle(1)
    witness = circle(0)
    # In the affine circle charts the tautological form is p dq.
    # The chart transitions are translations, so the zero pullback
    # also holds at the seams. A global primitive is the constant 0.
    coefficients = [p * dq for _, _, dq, p in witness]
    witness_rank = h0_rank(witness)
    zero_rank = h0_rank(zero)
    assert coefficients == [0, 0, 0]
    assert (witness_rank, zero_rank) == (1, 2)
    print('Exact coefficients of the pulled-back tautological form:', coefficients)
    print('Global primitive: 0')
    print(f'Integer H_0 ranks: witness={witness_rank}, full zero section={zero_rank}')
    print('Obstruction: a Hamiltonian diffeomorphism preserves H_0 rank.')


if __name__ == '__main__':
    main()
