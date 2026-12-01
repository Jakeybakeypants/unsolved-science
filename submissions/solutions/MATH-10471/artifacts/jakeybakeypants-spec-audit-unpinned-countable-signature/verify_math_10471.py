def audit(n, operation_count):
    full = (1 << n) - 1
    forced = (1 << operation_count) - 1
    # Operation j maps every input to j. On any nonzero subset,
    # its image is exactly the singleton represented by bit j.
    closed = []
    for subset in range(1, full + 1):
        hull = subset
        for j in range(operation_count):
            hull |= 1 << j
        if hull == subset:
            closed.append(subset)
    proper = sum(subset != full for subset in closed)
    singleton_hulls = {((1 << i) | forced).bit_count() for i in range(n)}
    assert proper == (1 << (n - operation_count)) - 1
    assert singleton_hulls == ({n} if operation_count == n else {operation_count, operation_count + 1})
    print(f'n={n}, unary operations={operation_count}, subsets checked={full}, proper subalgebras={proper}, singleton hull sizes={sorted(singleton_hulls)}')

for size in (8, 12, 16):
    audit(size, size)
    audit(size, 3)

print('Exact infinite argument: for each a in a carrier A of size aleph_omega, include the unary map f_a(x)=a. If S is a subalgebra and s belongs to S, then f_a(s)=a belongs to S for every a in A, so S=A.')
print('This construction uses aleph_omega distinct operation symbols. With at most countably many finitary symbols, there are only countably many finite terms in one variable, so no singleton can generate a carrier of size aleph_omega. This separates the constructions, not the existence questions.')