def run(index, argument, budget):
    if index < 2:
        return index if budget else None
    # Each instruction has four unary fields, each terminated by a zero.
    fields = format(index - 2, 'b')[1:].split('0')
    if fields[-1] or (len(fields) - 1) % 4:
        return None
    words = [len(field) for field in fields[:-1]]
    program = list(zip(words[0::4], words[1::4], words[2::4], words[3::4]))
    registers = {0: argument}
    pc = 0
    for _ in range(budget):
        if not 0 <= pc < len(program):
            return None
        op, reg, first, second = program[pc]
        value = registers.get(reg, 0)
        if op == 0:
            return value
        if op == 1:
            registers[reg] = value + 1
            pc = first
        elif op == 2:
            if value == 0:
                pc = first
            else:
                registers[reg] = value - 1
                pc = second
        else:
            return None
    return None


def signature(depth, cutoff=None):
    # A level is exactly the set of bit strings satisfying its forced bits.
    steps = depth if cutoff is None else min(depth, cutoff)
    mask = ones = 0
    for index in range(steps):
        result = run(index, index, steps)
        if result in (0, 1):
            mask |= 1 << index
            ones |= (1 - result) << index
    return mask, ones


def level_size(depth, mask):
    return 1 << (depth - mask.bit_count())


def main():
    cutoff = 32
    total = 0
    for depth in range(cutoff + 1):
        hard = signature(depth)
        control = signature(depth, cutoff)
        assert hard == control
        total += level_size(depth, hard[0])
    fixed_mask, path = signature(cutoff, cutoff)
    print(f'Identical complete level sets at all {cutoff + 1} checked depths.')
    print(f'Exact common node count at depth {cutoff}: {level_size(cutoff, fixed_mask):,}')
    print(f'Exact common node count summed over checked depths: {total:,}')
    # This computable control path uses zeros at all positions beyond its fixed bits.
    index = 42
    depth = index + 1
    assert run(index, index, depth) == 0
    control_mask, control_bits = signature(depth, cutoff)
    hard_mask, hard_bits = signature(depth)
    assert path & control_mask == control_bits
    assert hard_bits & (1 << index) and not path & (1 << index)
    assert path & hard_mask != hard_bits
    print(f'At depth {depth}, the control path fails the hard tree at bit {index}: 0 versus required 1.')
    print('Unbounded argument: each total computable binary path has a register program index e.')
    print('At depth at least e+1 and its halting time on e, the hard tree forces the opposite bit.')


if __name__ == '__main__':
    main()
